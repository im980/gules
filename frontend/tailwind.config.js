/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#275EFE',
        accent: '#00C48C',
        'neutral-bg': '#F6F8FB',
        'card-bg': '#FFFFFF',
        danger: '#FF5A5F',
      },
      fontFamily: {
        sans: ['Inter', 'Cairo', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
