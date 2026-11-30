import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile } from "remotion";
import { E1 } from "./escenas/E1";
import { E2 } from "./escenas/E2";
import { E3 } from "./escenas/E3";
import { E4 } from "./escenas/E4";
import { E5 } from "./escenas/E5";
import { FPS, T } from "./util";

const ESCENAS: [keyof typeof T.escenas, React.FC][] = [["e1", E1], ["e2", E2], ["e3", E3], ["e4", E4], ["e5", E5]];

export const Trailer: React.FC<{ conAudio?: boolean }> = ({ conAudio = true }) => (
  <AbsoluteFill style={{ background: "#F6EEE2" }}>
    <AbsoluteFill style={{ filter: "saturate(1.08) contrast(1.03)" }}>
      {ESCENAS.map(([k, Escena]) => {
        const [a, b] = T.escenas[k];
        return (
          <Sequence key={k} from={Math.round(a * FPS)} durationInFrames={Math.round((b - a) * FPS)}>
            <Escena />
          </Sequence>
        );
      })}
    </AbsoluteFill>
    {/* viñeta muy suave */}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 62%, rgba(70,40,20,0.14) 100%)" }} />
    {conAudio ? <Audio src={staticFile("audio/mezcla.wav")} /> : null}
  </AbsoluteFill>
);
