import React from "react";
import { Composition } from "remotion";
import { Chapter, Words, Questions, BigYear, Books, Closing } from "./scenes/holiday";
import { Waveform } from "./scenes/wave";
import { MapPins } from "./scenes/geo4";
import { CreditsCard, CreditsRoll } from "./scenes/credits";

const FPS = 30;
type AnyProps = { dur?: number } & Record<string, unknown>;
const reg = (id: string, component: React.FC<any>, dur: number, props: Record<string, unknown> = {}) => (
  <Composition key={id} id={id} component={component} width={1920} height={1080} fps={FPS} durationInFrames={Math.round(dur * FPS)}
    defaultProps={{ dur, ...props } as AnyProps}
    calculateMetadata={({ props }: { props: AnyProps }) => ({ durationInFrames: Math.max(15, Math.round((props.dur ?? dur) * FPS)) })} />
);

export const Root: React.FC = () => (
  <>
    {reg("Chapter", Chapter, 4.2, { title: "The Art of Gathering", kicker: "B. SMITH", bg: "bg/c5.jpg" })}
    {reg("Words", Words, 14, { heading: "Her story", items: [{ text: "a model" }, { text: "a restaurateur" }, { text: "a television host" }, { text: "an author" }], cues: {} })}
    {reg("Questions", Questions, 9, { qs: ["What do we want to preserve?", "What can we create?", "How do we make the people around us feel included?"], cues: { q0: 1.2, q1: 3.0, q2: 4.8 } })}
    {reg("BigYear", BigYear, 8, { kicker: "Mademoiselle · July", big: "1976", line: "One of the first Black women on the cover", chips: [], cues: {} })}
    {reg("Books", Books, 10, { titles: ["Entertaining and Cooking for Friends", "Rituals and Celebrations", "B. Smith Cooks Southern-Style"], cues: {} })}
    {reg("Closing", Closing, 11, { cues: {} })}
    {reg("MapPins", MapPins, 12, { lit: ["36", "11"], pins: [{ label: "Manhattan", sub: "1986", lon: -73.98, lat: 40.76, cue: "p0", side: "l", dx: 46 }, { label: "Washington, D.C.", lon: -77.04, lat: 38.9, cue: "p1", side: "l", dx: 46 }, { label: "Sag Harbor", lon: -72.29, lat: 41.0, cue: "p2", dx: 46 }], routes: [{ from: 0, to: 1, cue: "p1" }, { from: 0, to: 2, cue: "p2" }], cam: [{ t: 0, lon: -75.3, lat: 40.2, z: 5.2 }], cues: { p0: 1.0, p1: 3.6, p2: 6.0 } })}
    {reg("Waveform", Waveform, 12, { vizFile: "viz/demo.json", variant: "portrait", portrait: "photos/portrait_demo.jpg", who: "B. SMITH", source: "NPR · Weekend Edition Sunday · Oct. 25, 2009", words: [[1.0, "Mine"], [1.3, "is"], [1.5, "a"], [1.7, "map,"], [2.6, "and"], [2.8, "then"], [3.0, "you"], [3.2, "take"], [3.5, "that"], [3.7, "map"]] })}
    {reg("CreditsCard", CreditsCard, 10, { lines: [["Photography", "Individual credited photographers"], ["Archival Footage", "Broadcast and publisher archives"], ["Archival Imagery", "Magazines, photo agencies & publishers"]], note: "Individual credits and licensing details appear in the video description.", producers: "Angelia Stone & Cheryl Pullins", copyright: "© 2026 HOPE Media Group" })}
    {reg("CreditsRoll", CreditsRoll, 30, { sections: [{ title: "PHOTOGRAPHY", lines: ["Photographer / Agency"] }] })}
  </>
);
