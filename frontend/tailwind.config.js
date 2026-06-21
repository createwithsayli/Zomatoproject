/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        surface: '#fcf9f8',
        'surface-dim': '#dcd9d9',
        'on-surface': '#1b1b1b',
        primary: '#E23744', // Crave Red from DESIGN.md
        'primary-dark': '#b7122a', // Primary from YAML
        'rating-gold': '#F5A623',
        'status-green': '#24963F',
        outline: '#8f6f6e',
        background: '#ffffff',
        panel: '#f8f8f8',
        text: '#1c1c1c',
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      },
      boxShadow: {
        'level-1': '0px 4px 12px rgba(0, 0, 0, 0.05)',
        'level-2': '0px 8px 24px rgba(0, 0, 0, 0.08)',
        'level-3': '0px 16px 48px rgba(0, 0, 0, 0.12)',
      },
      borderRadius: {
        sm: '0.25rem',
        DEFAULT: '0.5rem',
        md: '0.75rem',
        lg: '1rem',
        xl: '1.5rem',
        full: '9999px',
      },
      spacing: {
        xs: '4px',
        sm: '8px',
        md: '16px',
        lg: '24px',
        xl: '32px',
        xxl: '48px',
      }
    },
  },
  plugins: [],
};
