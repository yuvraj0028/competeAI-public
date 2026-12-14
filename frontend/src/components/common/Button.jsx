import React from 'react';
import { Loader2 } from 'lucide-react';

export const Button = ({ 
  children, 
  loading = false, 
  variant = 'primary', 
  className = '', 
  disabled = false, 
  icon: Icon,
  ...props 
}) => {
  const getVariantClass = () => {
    switch (variant) {
      case 'primary': return 'btn-primary';
      case 'secondary': return 'btn-secondary';
      case 'danger': return 'btn-danger';
      default: return 'btn-primary';
    }
  };

  return (
    <button
      className={`${getVariantClass()} ${className} ${loading ? 'opacity-80 cursor-not-allowed' : ''}`}
      disabled={disabled || loading}
      {...props}
    >
      {loading ? (
        <>
          <Loader2 className="animate-spin" size={18} />
          <span>Please wait...</span>
        </>
      ) : (
        <>
          {Icon && <Icon size={18} />}
          {children}
        </>
      )}
    </button>
  );
};
