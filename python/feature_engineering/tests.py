"""Offline integration tests for every rebuild. Never query live data here."""
import unittest
from base import *
from teams import names
from players import all_fields
from export import web

class Store(unittest.TestCase):
    def empty(self,sql):
        row=q('select * from ('+sql+') t limit 1').fetchone()
        self.assertIsNone(row,(sql,row))

    def test_prior_games_only(self):
        for name in ['hist','player_hist']:
            self.empty(f"""select * from {name} where ended>=cutoff or game_id=source_id
                or sy not between season-1 and season or ended is null""")
        self.empty("select * from baseline b join games g on g.season=b.season-1 where g.last_snap>=b.cutoff")
        self.empty("select * from games where home_score is not null and (kickoff is null or last_snap<=kickoff)")
        self.empty("select * from games join rawplay using(game_id) where play_type in ('pass','run') and ts<kickoff")

    def test_windows(self):
        for name in ('team_roll','player_roll'):
            self.empty(f"""select team,period,games from {name} where latest_source>=cutoff or
                (period like 'last%' and games>try_cast(right(period,1) as int))""")
        self.empty("""with agg as (select h.team,h.cutoff,h.grain,sum(o_epa*o_epa_n)/sum(o_epa_n) val,
           sum(o_epa_n) n from hist h join team_obs o on o.game_id=h.source_id and o.team=h.team
           where h.rn<=4 group by all)
           select t.cutoff from team_roll t join agg a using(team,cutoff,grain)
           where t.period='last4' and (abs(t.o_epa-val)>1e-8 or t.o_epa_n<>n)""")

    def test_production_gate(self):
        for path in (STORE/'production').glob('*.parquet'):
            self.empty(f"select cutoff from '{path.as_posix()}' where cutoff<=timestamptz '{stamp}' or cutoff is null")
        self.empty(f"select * from team_obs where last_snap>=timestamptz '{stamp}'")
        self.empty(f"select * from depth where snapshot_utc>timestamptz '{stamp}'")
        self.empty("select * from 'store/market/market_features.parquet'")
        self.empty("""select * from personnel where snapshot>=cutoff or date_modified>=cutoff""")
        # Missing publication vintages: decline any same-season use of post-2022 participation.
        self.empty("""select distinct season from 'store/production/offensive_scheme.parquet'
            where season>=2023 and period='season' and dim in ('coverage','pressure','formation','off_personnel','man_zone')""")
        self.empty("""select season from 'store/production/team_game.parquet' where season>=2023 and period='season'
            and (o_pressure is not null or d_pressure is not null)""")
        self.empty("""select * from 'store/production/personnel.parquet' where snapshot is null""")

    def test_identifiers(self):
        self.assertEqual(32,q('select count(distinct team) from sides').fetchone()[0])
        for table in ('stats','snaps'):
            self.empty(f'select game_id,team from {table} anti join sides using(game_id,team)')
        self.empty('select game_id,team from team_obs group by all having count(*)<>1')
        self.empty('select game_id,team from player_obs anti join sides using(game_id,team)')
        self.empty("select player_key from player_obs where not regexp_full_match(player_key,'[0-9]{2}-[0-9]{7}')")
        self.empty('select team,cutoff,player_key,grain from personnel group by all having count(*)<>1')
        self.empty('select * from player_hist h anti join player_obs p on h.player_key=p.player_key and h.source_id=p.game_id and h.source_team=p.team')

    def test_denominators(self):
        for table,cols in [('team_roll',names),('player_roll',list(all_fields))]:
            for start in range(0,len(cols),8):
                cond=' or '.join(f"({c}_n<0 or ({c}_n=0)<>({c} is null) or not isfinite({c}))" for c in cols[start:start+8])
                self.empty(f'select cutoff from {table} where '+cond)
        self.empty("""select * from player_obs where target_share not between 0 and 1 or
        carry_share not between 0 and 1 or rz_share not between 0 and 1 or snap_share not between 0 and 1
        or (status='snaps_no_stats' and targets is not null)""")
        self.empty("select * from plays where box_p not between 0 and 11 or box_f not between 0 and 11")
        self.empty(f"""select game_id,play_id from plays join {source('ftn_charting_')} using(game_id,play_id)
          where (n_blitzers_out_of_range and blitz is not null) or (n_defense_box_out_of_range and box_f is not null)""")

    def test_split_integrity(self):
        for table in ('offensive','defensive'):
            self.empty(f"""select cutoff from {table} where latest_source>=cutoff or n<=0 or n>observed
              or frequency not between 0 and 1 or epa_n>n or success not between 0 and 1""")
        self.empty("select * from interactions where latest_source>=cutoff or d_rate_adj not between 0 and 1 or o_rate_adj not between 0 and 1")
        self.empty('select * from player_splits where latest_source>=cutoff')
        self.empty('select * from ratings where latest_source>=cutoff')
        self.empty("""select * from ratings r join targets t using(season,cutoff,team)
           where t.season=(select min(season) from games) and t.week=1 and t.grain='week'""")

    def test_delayed_sources_and_market_isolation(self):
        for item in imports:
            if item['dataset']=='pbp_participation':
                year=int(item['file'][-12:-8])
                if year>=2023:
                    final=q("select max(last_snap) from games where season=? and home_score is not null",[year]).fetchone()[0]
                    self.assertLess(final,datetime.fromisoformat(item['retrieved']))
                    self.empty(f"select * from games where season={year} and home_score is null")
        for path in (STORE/'production').glob('*.parquet'):
            fields=q(f"describe select * from '{path.as_posix()}'").fetchall()
            banned={'spread_line','total_line','result','home_score','away_score','vegas_wp','pts','allowed'}
            self.assertFalse(banned.intersection(c[0] for c in fields))
        self.empty("""select * from 'store/production/player_splits.parquet'
            where latest_source>=cutoff""")

    def test_adjustments_are_pre_cutoff(self):
        self.empty("""select * from baseline b join games g on g.season=b.season-1
           where g.last_snap>=b.cutoff""")
        self.empty("""select * from interactions i join targets t on i.season=t.season and i.week=t.week
            and t.team=i.team and t.grain='week' where t.cutoff>i.cutoff""")
        self.empty("""select game_id from interactions where o_epa_n>0 and o_adj is not null
            and (o_adj<least(o_epa,mu)-1e-9 or o_adj>greatest(o_epa,mu)+1e-9)""")

    def test_website_matches_parquet(self):
        web(True)

if __name__=='__main__':
    unittest.main(verbosity=2)
