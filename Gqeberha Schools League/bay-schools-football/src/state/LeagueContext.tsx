import {createContext,useContext,useState,type ReactNode} from 'react';
import {initialState} from '../data/sampleData';
import type {LeagueState} from '../types/league';
type ContextValue={state:LeagueState;setState:React.Dispatch<React.SetStateAction<LeagueState>>};
const LeagueContext=createContext<ContextValue|null>(null);
export function LeagueProvider({children}:{children:ReactNode}){const [state,setState]=useState(initialState);return <LeagueContext.Provider value={{state,setState}}>{children}</LeagueContext.Provider>}
export function useLeague(){const value=useContext(LeagueContext);if(!value)throw new Error('useLeague must be used inside LeagueProvider');return value;}
