'use client'

const STEPS = [
  { id: 1, label: '上传文件', icon: '⬆' },
  { id: 2, label: 'AI 解析', icon: '◎' },
  { id: 3, label: '用例预览', icon: '◫' },
  { id: 4, label: '审核脚本', icon: '⌥' },
  { id: 5, label: '执行 & 报告', icon: '▶' },
]

export default function StepNav({ current }: { current: number }) {
  return (
    <nav style={{
      display: 'flex', alignItems: 'center', gap: 0,
      padding: '0 24px', height: '56px',
      borderBottom: '1px solid var(--border)',
      background: 'var(--bg-panel)',
      position: 'relative', zIndex: 10,
    }}>
      {/* Logo */}
      <div style={{ marginRight: 32, display: 'flex', alignItems: 'center', gap: 10 }}>
        <div style={{
          width: 28, height: 28, borderRadius: 6,
          background: 'var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: 13, fontWeight: 700, color: '#0a0e14',
          fontFamily: 'var(--font-mono)',
        }}>AI</div>
        <span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--text-secondary)', letterSpacing: '0.1em' }}>
          TEST·GEN
        </span>
      </div>

      {/* Steps */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 0, flex: 1 }}>
        {STEPS.map((step, idx) => {
          const isDone = step.id < current
          const isActive = step.id === current
          const isFuture = step.id > current

          return (
            <div key={step.id} style={{ display: 'flex', alignItems: 'center' }}>
              {idx > 0 && (
                <div style={{
                  width: 32, height: 1,
                  background: isDone ? 'var(--accent)' : 'var(--border)',
                  transition: 'background 0.3s',
                }} />
              )}
              <div style={{
                display: 'flex', alignItems: 'center', gap: 7,
                padding: '4px 12px', borderRadius: 20,
                background: isActive ? 'rgba(0,212,170,0.1)' : 'transparent',
                border: isActive ? '1px solid rgba(0,212,170,0.3)' : '1px solid transparent',
                transition: 'all 0.2s',
              }}>
                <span style={{
                  width: 20, height: 20, borderRadius: '50%',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: 10, fontFamily: 'var(--font-mono)',
                  background: isDone ? 'var(--accent)' : isActive ? 'rgba(0,212,170,0.2)' : 'var(--bg-elevated)',
                  color: isDone ? '#0a0e14' : isActive ? 'var(--accent)' : 'var(--text-muted)',
                  border: isDone ? 'none' : isActive ? '1px solid var(--accent)' : '1px solid var(--border-bright)',
                  fontWeight: 700,
                }}>
                  {isDone ? '✓' : step.id}
                </span>
                <span style={{
                  fontSize: 12, fontWeight: isActive ? 600 : 400,
                  color: isDone ? 'var(--accent)' : isActive ? 'var(--text-primary)' : 'var(--text-muted)',
                  fontFamily: 'var(--font-sans)',
                  whiteSpace: 'nowrap',
                }}>
                  {step.label}
                </span>
              </div>
            </div>
          )
        })}
      </div>

      {/* Right label */}
      <div style={{
        fontFamily: 'var(--font-mono)', fontSize: 11,
        color: 'var(--text-muted)', letterSpacing: '0.08em',
      }}>
        STEP {current} / {STEPS.length}
      </div>
    </nav>
  )
}
