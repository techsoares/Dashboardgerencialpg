import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Force Vite to read the monorepo root .env file
export default defineConfig({
  envDir: '..',
  plugins: [react()],
  server: {
    port: 4000,
    strictPort: true,
  },
})
