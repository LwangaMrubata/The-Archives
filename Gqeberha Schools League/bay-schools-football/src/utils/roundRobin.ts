export function makeRoundRobin(teams:string[],doubleRound=false){
 const list=[...teams];if(list.length<2)return [];
 if(list.length%2===1)list.push('BYE');
 const rounds:string[][][]=[];const size=list.length;
 for(let r=0;r<size-1;r++){
  const games:string[][]=[];
  for(let i=0;i<size/2;i++){const home=list[i],away=list[size-1-i];if(home!=='BYE'&&away!=='BYE')games.push(r%2?[away,home]:[home,away]);}
  rounds.push(games);const fixed=list[0];const rest=list.slice(1);rest.unshift(rest.pop()!);list.splice(0,list.length,fixed,...rest);
 }
 if(doubleRound){const returnRounds=rounds.map(round=>round.map(([home,away])=>[away,home]));return [...rounds,...returnRounds];}
 return rounds;
}
