'use client'
import { useEffect, useRef, useState } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import toast from 'react-hot-toast'
import StepNav from '@/components/StepNav'
import { getReports } from '@/lib/api'

interface LogLine {
  line: string
  passed: number
  failed: number
  skipped: number
}

interface Report {
  exec_id: string
  status: string
  started_at: string
  finished_at?: string
  passed: number
  failed: number
  skipped: number
  report_path?: string
}

export default function ExecutePage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const taskId = searchParams.get('task') || ''
  const execId = searchParams.get('exec') || ''

  const [logs, setLogs] = useState<LogLine[]>([])
  const [status, setStatus] = useState<'running' | 'done' | 'error'>('running')
  const [summary, setSummary] = useState({ passed: 0, failed: 0, skipped: 0 })
  const [reports, setReports] = useState<Report[]>([])
  const [reportUrl, setReportUrl] = useState('')
  const logEndRef = useRef<HTMLDivElement>(null)
  const wsRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    if (!taskId) return
    // Connect WebSocket for real-time logs
    const wsUrl = `ws://localhost:8000/ws/task/${taskId}/logs`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onmessage = (e) => {
      try {
        const msg = JSON.parse(e.data)
        if (msg.type === 'log') {
          setLogs(prev => [...prev, { line: msg.line, passed: msg.passed, failed: msg.failed, skipped: msg.skipped }])
          setSummary({ passed: msg.passed, failed: msg.failed, skipped: msg.skipped })
        } else if (msg.type === 'done') {
          setStatus('done')
          setSummary({ passed: msg.passed, failed: msg.failed, skipped: msg.skipped })
          setReportUrl(msg.report_url || '')
          loadReports()
        } else if (msg.type === 'error') {
          setStatus('error')
          toast.error(msg.message)
        }
      } catch { }
    }
    ws.onerror = () => setStatus('error')

    return () => ws.close()
  }, [taskId])

  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  const loadReports = async () => {
    try {
      const data = await getReports(taskId)
      setReports(data)
    } catch { }
  }

  const getLineColor = (line: string) => {
    if (line.includes('PASSED')) return 'var(--accent)'
    if (line.includes('FAILED') || line.includes('ERROR')) return 'var(--red)'
    if (line.includes('SKIPPED')) return 'var(--blue)'
    if (line.includes('WARNING')) return 'var(--yellow)'
    return 'var(--text-secondary)'
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', position: 'relative', zIndex: 1 }}>
      <StepNav current={5} />

      <div style={{ flex: 1, display: 'flex', overflow: 'hidden' }}>
        {/* Log panel */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
          {/* Log header */}
          <div style={{
            padding: '14px 20px', background: 'var(--bg-panel)',
            borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', gap: 16,
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, flex: 1 }}>
              {status === 'running' && (
                <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--accent)', boxShadow: '0 0 8px var(--accent)', animation: 'pulse-accent 1.5s infinite' }} />
              )}
              {status === 'done' && <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--accent)' }} />}
              {status === 'error' && <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--red)' }} />}
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--text-secondary)' }}>
                {status === 'running' ? 'EXECUTING...' : status === 'done' ? 'COMPLETED' : 'ERROR'}
              </span>
            </div>
            {/* Summary badges */}
            <div style={{ display: 'flex', gap: 10 }}>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--accent)' }}>✓ {summary.passed} passed</span>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--red)' }}>✗ {summary.failed} failed</span>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--blue)' }}>⊘ {summary.skipped} skipped</span>
            </div>
          </div>

          {/* Log content */}
          <div style={{
            flex: 1, overflow: 'auto', padding: '16px 20px',
            background: 'var(--bg-base)', fontFamily: 'var(--font-mono)', fontSize: 12,
          }}>
            {logs.length === 0 && status === 'running' && (
              <div style={{ color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: 8 }}>
                <span className="animate-spin" style={{ display: 'inline-block' }}>⟳</span>
                等待执行日志...
              </div>
            )}
            {logs.map((log, i) => (
              <div key={i} style={{
                padding: '1px 0', color: getLineColor(log.line),
                lineHeight: 1.6, whiteSpace: 'pre-wrap', wordBreak: 'break-all',
              }}>
                {log.line}
              </div>
            ))}
            {status === 'done' && (
              <div style={{
                marginTop: 20, padding: '16px 20px',
                background: 'rgba(0,212,170,0.06)', border: '1px solid rgba(0,212,170,0.2)',
                borderRadius: 8,
              }}>
                <div style={{ color: 'var(--accent)', fontWeight: 600, marginBottom: 8 }}>✓ 执行完成</div>
                <div style={{ color: 'var(--text-secondary)', fontSize: 11 }}>
                  通过 {summary.passed} · 失败 {summary.failed} · 跳过 {summary.skipped}
                </div>
              </div>
            )}
            <div ref={logEndRef} />
          </div>
        </div>

        {/* Reports sidebar */}
        <div style={{
          width: 300, borderLeft: '1px solid var(--border)',
          background: 'var(--bg-panel)', display: 'flex', flexDirection: 'column',
        }}>
          <div style={{
            padding: '14px 16px', borderBottom: '1px solid var(--border)',
            fontFamily: 'var(--font-mono)', fontSize: 11, color: 'var(--text-muted)', letterSpacing: '0.1em',
          }}>
            REPORTS
          </div>

          {/* Current execution result */}
          {status === 'done' && (
            <div style={{ padding: 16, borderBottom: '1px solid var(--border)' }}>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 12 }}>当前执行结果</div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 8, marginBottom: 16 }}>
                {[
                  { label: 'PASSED', value: summary.passed, color: 'var(--accent)' },
                  { label: 'FAILED', value: summary.failed, color: 'var(--red)' },
                  { label: 'SKIP', value: summary.skipped, color: 'var(--blue)' },
                ].map(s => (
                  <div key={s.label} style={{
                    padding: '10px 8px', textAlign: 'center',
                    background: 'var(--bg-elevated)', borderRadius: 6, border: '1px solid var(--border)',
                  }}>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: 20, fontWeight: 700, color: s.color }}>{s.value}</div>
                    <div style={{ fontSize: 9, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', letterSpacing: '0.05em' }}>{s.label}</div>
                  </div>
                ))}
              </div>
              {reportUrl && (
                <a
                  href={reportUrl}
                  target="_blank"
                  rel="noreferrer"
                  style={{
                    display: 'block', textAlign: 'center', padding: '10px',
                    background: 'var(--accent)', color: '#0a0e14',
                    borderRadius: 6, fontWeight: 600, fontSize: 13, textDecoration: 'none',
                    transition: 'all 0.2s',
                  }}
                >
                  📊 查看 Allure 报告
                </a>
              )}
            </div>
          )}

          {/* History reports */}
          <div style={{ flex: 1, overflow: 'auto', padding: '12px 0' }}>
            <div style={{ padding: '0 16px 8px', fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
              历史记录
            </div>
            {reports.length === 0 ? (
              <div style={{ padding: '0 16px', fontSize: 12, color: 'var(--text-muted)' }}>暂无历史</div>
            ) : reports.map(r => (
              <div key={r.exec_id} style={{
                padding: '10px 16px', borderBottom: '1px solid var(--border)',
                cursor: 'pointer', transition: 'background 0.15s',
              }}
                onMouseEnter={e => (e.currentTarget.style.background = 'var(--bg-surface)')}
                onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: 10, color: 'var(--accent)' }}>{r.exec_id}</span>
                  <span style={{
                    fontSize: 9, fontFamily: 'var(--font-mono)',
                    color: r.status === 'done' ? 'var(--accent)' : r.status === 'running' ? 'var(--yellow)' : 'var(--red)',
                    border: `1px solid currentColor`, padding: '1px 5px', borderRadius: 3,
                  }}>{r.status.toUpperCase()}</span>
                </div>
                <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>
                  ✓{r.passed} ✗{r.failed} ⊘{r.skipped}
                </div>
                <div style={{ fontSize: 10, color: 'var(--text-muted)', marginTop: 2, fontFamily: 'var(--font-mono)' }}>
                  {new Date(r.started_at).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
