import type { Match } from '../types/league';
export type Standing = {team:string;P:number;W:number;D:number;L:number;GF:number;GA:number;GD:number;Pts:number};
export function calculateStandings(matches:Match[]) {
 const rows:Record<string,Standing>={};
 matches.filter(m=>m.status==='Final'||m.status==='Final · awarded'||m.status==='Final · Score disputed').forEach(m=>{
  if(m.homeScore===undefined||m.awayScore===undefined)return;
  [m.home,m.away].forEach(team=>rows[team]??={team,P:0,W:0,D:0,L:0,GF:0,GA:0,GD:0,Pts:0});
  const h=rows[m.home],a=rows[m.away]; h.P++;a.P++;h.GF+=m.homeScore;h.GA+=m.awayScore;a.GF+=m.awayScore;a.GA+=m.homeScore;
  if(m.homeScore>m.awayScore){h.W++;h.Pts+=3;a.L++;}else if(m.homeScore<m.awayScore){a.W++;a.Pts+=3;h.L++;}else{h.D++;a.D++;h.Pts++;a.Pts++;}
 });
 return Object.values(rows).map(r=>({...r,GD:r.GF-r.GA})).sort((a,b)=>b.Pts-a.Pts||b.GD-a.GD||b.GF-a.GF);
}
