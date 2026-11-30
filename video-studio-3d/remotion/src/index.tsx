import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame, useVideoConfig} from 'remotion';
import {PresenterCharacter3D, SatinMetricPill3D, StudioStage3D} from '../../shared-art-3d';

const Studio3DShowcase: React.FC = () => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill>
      <StudioStage3D width={width} height={height} cameraPosition={[0, 1.4, 5.0]}>
        <PresenterCharacter3D f={f} position={[0, -0.6, 0]} scale={0.95} pose="talk" mood="happy" />
      </StudioStage3D>
      <SatinMetricPill3D f={f} xPercent={50} yPercent={82} text="VIDEO STUDIO 3D · TEO ENGINE" variant="gold" />
    </AbsoluteFill>
  );
};

export const RemotionRoot: React.FC = () => (
  <Composition id="Studio3DShowcase" component={Studio3DShowcase} durationInFrames={90} fps={30} width={1080} height={1920} />
);

registerRoot(RemotionRoot);
