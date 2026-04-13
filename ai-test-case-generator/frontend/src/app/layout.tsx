import type { Metadata } from 'next'
import './globals.css'
import { Toaster } from 'react-hot-toast'

export const metadata: Metadata = {
  title: 'AI Test Case Generator',
  description: 'AI 驱动的测试用例生成与自动化执行工具',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh">
      <body>
        <Toaster
          position="top-right"
          toastOptions={{
            style: {
              background: 'var(--bg-elevated)',
              color: 'var(--text-primary)',
              border: '1px solid var(--border-bright)',
              fontFamily: 'var(--font-sans)',
              fontSize: '13px',
            },
          }}
        />
        {children}
      </body>
    </html>
  )
}
