import React from "react";
import { Composition } from "remotion";
import { Chapter } from "./scenes/Chapter";
import { Chicago, Detroit, LosAngeles, Setting227 } from "./scenes/geo";
import { OwnTimeline, Jobs, Beginner, SpinOff, JeffCast, TwoJobs, Emmys, Seasons } from "./scenes/story1";
import { Cast227, BuildQuote, MemoryLane, Theme227, NotOnly, Shows, AgeRuler, NinetyFive, Recap, HopeIntro, WhatIf, Closing } from "./scenes/story2";

const FPS = 30;
type AnyProps = { dur?: number } & Record<string, unknown>;
const reg = (id: string, component: React.FC<any>, dur: number, props: Record<string, unknown> = {}) => (
  <Composition key={id} id={id} component={component} width={1920} height={1080} fps={FPS} durationInFrames={Math.round(dur * FPS)}
    defaultProps={{ dur, ...props } as AnyProps}
    calculateMetadata={({ props }: { props: AnyProps }) => ({ durationInFrames: Math.max(15, Math.round((props.dur ?? dur) * FPS)) })} />
);

export const Root: React.FC = () => (
  <>
    {reg("Chapter", Chapter, 4.2, { title: "The HOPE Reflection: Still Becoming", kicker: "MARLA GIBBS", bg: "bg/c11.jpg" })}
    {reg("Chicago", Chicago, 14.6, { cues: { chicago: 3.1, depression: 6.6, segregation: 7.9, struggles: 9.8 } })}
    {reg("Detroit", Detroit, 5.5, { cues: { chicago: 1.8, detroit: 3.5 } })}
    {reg("LosAngeles", LosAngeles, 18.2, { cues: { la: 1.5, classes: 7.9, theater: 10.3, stage: 15.0 } })}
    {reg("Setting227", Setting227, 13.8, { cues: { building: 1.9, lives: 4.2, humor: 9.9 } })}
    {reg("OwnTimeline", OwnTimeline, 19.4, { cues: { trad: 2.3, own: 3.7, expiry: 7.5, reinvent: 10.1, chapters: 14.2, written: 18.2 } })}
    {reg("Jobs", Jobs, 23.2, { cues: { clerical: 4.8, admin: 5.7, united: 9.8, stable: 12.5, family: 14.7, decided: 21.1 } })}
    {reg("Beginner", Beginner, 21.9, { cues: { courage: 0.1, young: 4.2, classroom: 6.1, audition: 10.9, imagine: 15.0, responsibilities: 17.0 } })}
    {reg("SpinOff", SpinOff, 10.4, { cues: { aitf: 1.9, george: 4.4, manhattan: 8.3 } })}
    {reg("JeffCast", JeffCast, 9.8, { cues: { sherman: 1.2, isabel: 3.9, florence: 7.0 } })}
    {reg("TwoJobs", TwoJobs, 21.1, { cues: { tv: 8.8, job: 13.8, calls: 17.2 } })}
    {reg("Emmys", Emmys, 6.0, { cues: { five: 2.4, nominations: 4.0 } })}
    {reg("Seasons", Seasons, 8.0, { cues: { eleven: 1.4, ending: 2.8 } })}
    {reg("Cast227", Cast227, 22.0, { cues: { jackee: 0.1, regina: 9.3, hal: 17.4 } })}
    {reg("BuildQuote", BuildQuote, 16.9, { cues: { first: 2.3, chance: 6.4, table: 8.1, but_: 10.5, build: 12.9, others: 14.0 } })}
    {reg("MemoryLane", MemoryLane, 14.0, { cues: { lane: 1.6, jazz: 3.5, live: 6.3, theater: 9.6, spaces: 11.7 } })}
    {reg("Theme227", Theme227, 16.0, { cues: { sang: 0.1, theme: 2.0, recording: 10.6, jazz: 13.3 } })}
    {reg("NotOnly", NotOnly, 21.8, { cues: { one: 0.6, actress: 3.1, comedian: 5.7, mother: 8.3, business: 10.6, gifts: 13.4, choose: 18.7 } })}
    {reg("Shows", Shows, 9.5, { cues: { hughleys: 2.0, fresh: 3.3, blackish: 5.1, thisisus: 6.2 } })}
    {reg("AgeRuler", AgeRuler, 20.1, { cues: { teen: 2.3, forties: 5.9, decades: 7.9, reminder: 13.5, timeline: 17.7 } })}
    {reg("NinetyFive", NinetyFive, 7.0, { cues: { n95: 0.1, longevity: 4.4 } })}
    {reg("Recap", Recap, 24.5, { cues: { girl: 0.1, mother: 3.0, employee: 7.0, actress: 12.2, star: 16.4, creative: 19.6 } })}
    {reg("HopeIntro", HopeIntro, 23.6, { cues: { season: 5.7, grow: 8.3, change: 11.1, again: 14.9, dream: 17.8 } })}
    {reg("WhatIf", WhatIf, 6.0, { idx: 1, cues: {} })}
    {reg("Closing", Closing, 18.1, { cues: { story: 0.5, legacy: 3.4 } })}
  </>
);
