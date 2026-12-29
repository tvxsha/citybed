import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // The backend only accepts requests from port 5173, so never switch ports silently
  server: { port: 5173, strictPort: true },
})