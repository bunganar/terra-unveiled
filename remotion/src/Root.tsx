import React from "react";
import { TemplateDemos } from "./templates/demos";
import { ModelCompare } from "./tests/ModelCompare";
import { Ep008Scenes } from "./ep008/scenes"; // reference episode from the engine (THE LAST SHIFT); pattern for epNNN/scenes.tsx
import { Ep010Scenes } from "./ep010/scenes";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Ep008Scenes />
      <Ep010Scenes />
      <TemplateDemos />
      <ModelCompare />
    </>
  );
};
