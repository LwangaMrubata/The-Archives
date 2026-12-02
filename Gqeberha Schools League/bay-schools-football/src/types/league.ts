export type MatchStatus = 'Scheduled' | 'Postponed' | 'Awaiting result' | 'Awaiting admin approval' | 'Scores don’t match' | 'Final' | 'Final · awarded' | 'Final · Score disputed';
export type Match = { id:number; round:number; date:string; time:string; home:string; away:string; venue:string; status:MatchStatus; published:boolean; homeScore?:number; awayScore?:number; submissions?:{home?:number;away?:number}; };
export type School = { id:number; name:string; teams:string[]; representative:boolean };
export type AccessRequest = {id:number;name:string;school:string;email:string;date:string};
export type LeagueState = {matches:Match[]; schools:School[]; requests:AccessRequest[]; messages:{id:number;title:string;body:string;date:string;read:boolean}[]; reports:{id:number;title:string;school:string;match:string;comment:string;handled:boolean}[]; disputes:{id:number;matchId:number;school:string;believedHome:number;believedAway:number;reason:string;open:boolean;note?:string}[]};
