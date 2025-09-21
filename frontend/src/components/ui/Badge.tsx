'use client';

import { forwardRef, HTMLAttributes } from 'react';
import { cn } from '@/lib/utils';

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: 'primary' | 'secondary' | 'success' | 'warning' | 'error' | 'info';
  size?: 'sm' | 'md' | 'lg';
  dot?: boolean;
}

const Badge = forwardRef<HTMLSpanElement, BadgeProps>(
  ({ className, variant = 'primary', size = 'md', dot = false, children, ...props }, ref) => {
    const baseClasses = 'inline-flex items-center font-medium rounded-full';

    const variantClasses = {
      primary: 'bg-primary-100 text-primary-800',
      secondary: 'bg-gray-100 text-gray-800',
      success: 'bg-success-100 text-success-800',
      warning: 'bg-warning-100 text-warning-800',
      error: 'bg-error-100 text-error-800',
      info: 'bg-blue-100 text-blue-800',
    };

    const sizeClasses = {
      sm: dot ? 'px-1.5 py-0.5 text-xs' : 'px-2 py-0.5 text-xs',
      md: dot ? 'px-2 py-1 text-sm' : 'px-2.5 py-0.5 text-sm',
      lg: dot ? 'px-2.5 py-1.5 text-base' : 'px-3 py-1 text-base',
    };

    const dotClasses = {
      primary: 'bg-primary-400',
      secondary: 'bg-gray-400',
      success: 'bg-success-400',
      warning: 'bg-warning-400',
      error: 'bg-error-400',
      info: 'bg-blue-400',
    };

    const dotSizeClasses = {
      sm: 'h-1.5 w-1.5',
      md: 'h-2 w-2',
      lg: 'h-2.5 w-2.5',
    };

    return (
      <span
        ref={ref}
        className={cn(
          baseClasses,
          variantClasses[variant],
          sizeClasses[size],
          className
        )}
        {...props}
      >
        {dot && (
          <span
            className={cn(
              'rounded-full mr-1.5',
              dotClasses[variant],
              dotSizeClasses[size]
            )}
          />
        )}
        {children}
      </span>
    );
  }
);

Badge.displayName = 'Badge';

export { Badge };
