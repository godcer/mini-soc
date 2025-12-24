/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            fontFamily: {
                sans: ['Inter', 'sans-serif'],
                mono: ['JetBrains Mono', 'monospace'],
            },
            colors: {
                cyber: {
                    dark: '#050505',
                    panel: '#0F1115',
                    primary: '#00F0FF', // Neon Cyan
                    secondary: '#7000FF', // Electric Purple
                    danger: '#FF2E63', // Neon Red
                    success: '#00FF9D', // Matrix Green
                    warning: '#F9D71C', // Cyber Yellow
                }
            },
            boxShadow: {
                'glow-primary': '0 0 20px rgba(0, 240, 255, 0.3)',
                'glow-danger': '0 0 20px rgba(255, 46, 99, 0.3)',
            },
            animation: {
                'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
            }
        },
    },
    plugins: [],
}
