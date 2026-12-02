import type { LeagueState } from '../types/league';
export const initialState: LeagueState = {
 schools:[
  {id:1,name:'Grey High',teams:['Boys U14','Boys U15','Boys U17','Boys U19'],representative:true},
  {id:2,name:'Pearson High',teams:['Boys U14','Boys U15','Boys U17'],representative:true},
  {id:3,name:'Alexander Road',teams:['Boys U14','Boys U17','Girls U16'],representative:true},
  {id:4,name:'Westview',teams:['Boys U15','Boys U17'],representative:false},
  {id:5,name:'Victoria Park',teams:['Boys U14','Boys U19','Girls U19'],representative:true},
  {id:6,name:'Sanctor',teams:['Boys U15','Boys U17'],representative:true}
 ],
 matches:[
  {id:1,round:5,date:'2026-12-03',time:'14:00',home:'Grey High',away:'Pearson High',venue:'Grey High A Field',status:'Scheduled',published:true},
  {id:2,round:5,date:'2026-12-04',time:'14:30',home:'Alexander Road',away:'Westview',venue:'Alexander Road',status:'Postponed',published:true},
  {id:3,round:4,date:'2026-11-27',time:'14:00',home:'Victoria Park',away:'Sanctor',venue:'Victoria Park',status:'Awaiting result',published:true,submissions:{home:2}},
  {id:4,round:4,date:'2026-11-26',time:'14:00',home:'Grey High',away:'Alexander Road',venue:'Grey High A Field',status:'Awaiting admin approval',published:true,submissions:{home:3,away:1}},
  {id:5,round:3,date:'2026-11-20',time:'14:00',home:'Pearson High',away:'Victoria Park',venue:'Pearson High',status:'Scores don’t match',published:true,submissions:{home:2,away:1}},
  {id:6,round:3,date:'2026-11-19',time:'14:00',home:'Sanctor',away:'Grey High',venue:'Sanctor',status:'Final',published:true,homeScore:1,awayScore:2},
  {id:7,round:2,date:'2026-11-12',time:'14:00',home:'Westview',away:'Pearson High',venue:'Westview',status:'Final · awarded',published:true,homeScore:0,awayScore:3},
  {id:8,round:2,date:'2026-11-11',time:'14:00',home:'Alexander Road',away:'Victoria Park',venue:'Alexander Road',status:'Final · Score disputed',published:true,homeScore:2,awayScore:2},
  {id:9,round:6,date:'2026-12-10',time:'14:00',home:'Grey High',away:'Westview',venue:'Grey High A Field',status:'Scheduled',published:false}
 ],
 requests:[{id:1,name:'Siyanda Mbeki',school:'Westview',email:'siyanda@westview.example',date:'1 Dec 2026'},{id:2,name:'Aphiwe Jacobs',school:'Sanctor',email:'aphiwe@sanctor.example',date:'30 Nov 2026'}],
 messages:[{id:1,title:'Result submission reminder',body:'Please submit the score for your latest fixture against Victoria Park.',date:'Today, 09:15',read:false},{id:2,title:'Fixture update',body:'Your Round 5 fixture has been scheduled. Please check the match centre.',date:'Yesterday',read:false},{id:3,title:'Welcome to the league portal',body:'You can submit scores and follow league decisions here.',date:'25 Nov 2026',read:true}],
 reports:[{id:1,title:'Venue access issue',school:'Grey High',match:'Grey High vs Pearson High',comment:'The away team bus entrance will be closed on match day. Please confirm the alternative entrance.',handled:false}],
 disputes:[{id:1,matchId:8,school:'Alexander Road',believedHome:1,believedAway:2,reason:'Our representative recorded a 1–2 result, not 2–2.',open:true},{id:2,matchId:6,school:'Sanctor',believedHome:0,believedAway:2,reason:'Resolved after reviewing both submissions.',open:false,note:'Original approved score retained.'}]
};
