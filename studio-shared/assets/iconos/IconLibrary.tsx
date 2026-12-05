import type {IconDefinition} from "@fortawesome/fontawesome-svg-core";
import {icon} from "@fortawesome/fontawesome-svg-core";

export type SimpleIconDefinition = {
  title: string;
  hex: string;
  path: string;
};

export function FontAwesomeIcon({
  icon: iconDefinition,
  size = 24,
  color = "currentColor",
  className,
}: {
  icon: IconDefinition;
  size?: number;
  color?: string;
  className?: string;
}) {
  const svg = icon(iconDefinition, {styles: {color}});

  return (
    <span
      className={className}
      style={{display: "inline-flex", width: size, height: size}}
      dangerouslySetInnerHTML={{__html: svg.html.join("")}}
    />
  );
}

export function SimpleIcon({
  icon,
  size = 24,
  color,
  className,
}: {
  icon: SimpleIconDefinition;
  size?: number;
  color?: string;
  className?: string;
}) {
  const fill = color ?? `#${icon.hex}`;

  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox="0 0 24 24"
      role="img"
      aria-label={icon.title}
    >
      <path d={icon.path} fill={fill} />
    </svg>
  );
}
