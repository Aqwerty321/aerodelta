import { useEffect } from 'react';
import { motion, useMotionValue, useSpring, useTransform } from 'motion/react';
import type { CSSProperties } from 'react';

interface Props {
  value: number;
  decimals?: number;
  className?: string;
  style?: CSSProperties;
}

/** Live numeric readout that springs smoothly to the current value. */
export default function AnimatedNumber({ value, decimals = 0, className, style }: Props) {
  const mv = useMotionValue(value);
  const spring = useSpring(mv, { stiffness: 90, damping: 20, mass: 0.6 });
  const text = useTransform(spring, (v) =>
    v.toLocaleString('en-US', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    }),
  );

  useEffect(() => {
    mv.set(value);
  }, [value, mv]);

  return (
    <motion.span className={className} style={style}>
      {text}
    </motion.span>
  );
}
