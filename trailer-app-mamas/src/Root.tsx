import React from "react";
import { Composition } from "remotion";
import { Trailer } from "./Trailer";
import { DUR_FRAMES, FPS } from "./util";

export const Root: React.FC = () => (
  <>
    <Composition id="Trailer" component={Trailer} width={1080} height={1920} fps={FPS} durationInFrames={DUR_FRAMES} defaultProps={{ conAudio: true }} />
    <Composition id="TrailerMudo" component={Trailer} width={1080} height={1920} fps={FPS} durationInFrames={DUR_FRAMES} defaultProps={{ conAudio: false }} />
  </>
);
