'use client'
import { useEffect, useState, useCallback } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import toast from 'react-hot-toast'
import StepNav from '@/components/StepNav'
import { getCases, updateCases, exportExcel, type TestCase } from '@/lib/api'

const PRIORITY_MAP: Record<string, string> = { P0: 'badge-p0', P1: 'badge-p1', P2: 'badge-p2', P3: 'badge-p3' }

function EditableCell({
  value, onChange, multiline = false
}: { value: string, onChange: (v: string) => void, multiline?: boolean }) {
  const [editing, setEditing] = useState(false)
  const [draft, setDraft] = useState(value)

  if (editing) {
    const props = {
      value: draft,
      onChange: (e: any) => setDraft(e.target.value),
      onBlur: () => { onChange(draft); setEditing(false) },
      autoFocus: true,
      style: {
        width: '100%', background: 'var(--bg-elevated)',
        border: '1px solid var(--accent)', borderRadius: 4,
        color: 'var(--text-primary)', padding: '4px 8px',
        fontFamily: 'var(--font-sans)', fontSize: 12,
        outline: 'none', resize: 'vertical' as const,
        minHeight: multiline ? 60 : 'auto',
      },
    }
    return multiline
      ? <textarea {...props} rows={3} />
      : <input {...props} />
  }
  return (
    <div
      onClick={() => { setDraft(value); setEditing(true) }}
      style={{
        cursor: 'text', padding: '2px 4px', borderRadius: 4,
        minHeight: 20, whiteSpace: 'pre-wrap',
        transition: 'background 0.15s',
      }}
      onMouseEnter={e => (e.currentTarget.style.background = 'var(--bg-elevated)')}
      onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}
    >
      {value || <span style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>—</span>}
    </div>
  )
}

export default function CasesPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const taskId = searchParams.get('task') || ''

  const [cases, setCases] = useState<TestCase[]>([])
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [filter, setFilter] = useState('')
  const [filterPrio, setFilterPrio] = useState('ALL')

  useEffect(() => {
    if (!taskId) return
    getCases(taskId).then(data => { setCases(data); setLoading(false) })
      .catch(() => { toast.error('加载用例失败'); setLoading(false) })
  }, [taskId])

  const updateCase = useCallback((idx: number, field: keyof TestCase, value: any) => {
    setCases(prev => {
      const next = [...prev]
      next[idx] = { ...next[idx], [field]: value }
      return next
    })
  }, [])

  const handleSave = async () => {
    setSaving(true)
    try {
      await updateCases(taskId, cases)
      toast.success('用例已保存')
    } catch { toast.error('保存失败') }
    finally { setSaving(false) }
  }

  const filteredCases = cases.filter(c => {
    const matchText = !filter || c.title.includes(filter) || c.suite1.includes(filter)
    const matchPrio = filterPrio === 'ALL' || c.priority === filterPrio
    return matchText && matchPrio
  })

  const warnCount = cases.filter(c => c.warnings?.length > 0).length

  if (loading) return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', zIndex: 1, position: 'relative' }}>
      <StepNav current={3} />
      <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontSize: 24, marginBottom: 12, color: 'var(--accent)', animation: 'spin 1s linear infinite', display: 'inline-block' }}>⟳</div>
          <div style={{ color: 'var(--text-secondary)' }}>加载用例中...</div>
        </div>
      </div>
    </div>
  )

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', position: 'relative', zIndex: 1 }}>
      <StepNav current={3} />

      <div style={{ padding: '20px 24px', borderBottom: '1px solid var(--border)', background: 'var(--bg-panel)', display: 'flex', alignItems: 'center', gap: 16 }}>
        {/* Stats */}
        <div style={{ display: 'flex', gap: 16, flex: 1 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: 22, color: 'var(--accent)', fontWeight: 600 }}>{cases.length}</span>
            <span style={{ color: 'var(--text-secondary)', fontSize: 12 }}>条用例</span>
          </div>
          {warnCount > 0 && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '4px 10px', background: 'rgba(255,182,39,0.1)', border: '1px solid rgba(255,182,39,0.3)', borderRadius: 6 }}>
              <span style={{ color: 'var(--yellow)', fontSize: 12 }}>⚠ {warnCount} 条有字段警告</span>
            </div>
          )}
          {/* Priority filter */}
          <div style={{ display: 'flex', gap: 6 }}>
            {['ALL', 'P0', 'P1', 'P2', 'P3'].map(p => (
              <button key={p} onClick={() => setFilterPrio(p)} style={{
                padding: '3px 10px', borderRadius: 4, cursor: 'pointer', fontSize: 11, fontFamily: 'var(--font-mono)',
                background: filterPrio === p ? 'var(--accent)' : 'var(--bg-elevated)',
                color: filterPrio === p ? '#0a0e14' : 'var(--text-secondary)',
                border: filterPrio === p ? 'none' : '1px solid var(--border)',
                fontWeight: 600, transition: 'all 0.15s',
              }}>{p}</button>
            ))}
          </div>
        </div>
        {/* Search */}
        <input
          placeholder="搜索用例标题 / Suite..."
          value={filter}
          onChange={e => setFilter(e.target.value)}
          style={{
            background: 'var(--bg-elevated)', border: '1px solid var(--border-bright)',
            borderRadius: 6, padding: '6px 12px', color: 'var(--text-primary)',
            fontFamily: 'var(--font-sans)', fontSize: 12, width: 220, outline: 'none',
          }}
        />
        {/* Actions */}
        <button className="btn-secondary" onClick={handleSave} disabled={saving} style={{ fontSize: 13 }}>
          {saving ? '保存中...' : '💾 保存修改'}
        </button>
        <button className="btn-primary" onClick={() => exportExcel(taskId)} style={{ fontSize: 13 }}>
          ⬇ 下载 Excel
        </button>
        <button className="btn-secondary" onClick={() => router.push(`/scripts?task=${taskId}`)} style={{ fontSize: 13 }}>
          审核脚本 →
        </button>
      </div>

      {/* Table */}
      <div style={{ flex: 1, overflow: 'auto', padding: '0 0 40px' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 12 }}>
          <thead>
            <tr style={{ background: 'var(--bg-panel)', position: 'sticky', top: 0, zIndex: 5 }}>
              {['Suite一', 'Suite二', 'Suite三', '用例标题', '优先级', 'Tags', '前置条件', '执行步骤', '预期结果'].map(h => (
                <th key={h} style={{
                  padding: '10px 12px', textAlign: 'left', fontFamily: 'var(--font-mono)',
                  fontSize: 11, color: 'var(--text-muted)', fontWeight: 500,
                  borderBottom: '1px solid var(--border)', whiteSpace: 'nowrap',
                  letterSpacing: '0.05em',
                }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filteredCases.map((c, idx) => {
              const realIdx = cases.indexOf(c)
              const hasWarn = c.warnings?.length > 0
              return (
                <tr key={c.id} style={{
                  borderBottom: '1px solid var(--border)',
                  background: hasWarn ? 'rgba(255,182,39,0.03)' : idx % 2 === 0 ? 'transparent' : 'rgba(255,255,255,0.01)',
                  transition: 'background 0.15s',
                }}
                  onMouseEnter={e => (e.currentTarget.style.background = 'var(--bg-surface)')}
                  onMouseLeave={e => (e.currentTarget.style.background = hasWarn ? 'rgba(255,182,39,0.03)' : idx % 2 === 0 ? 'transparent' : 'rgba(255,255,255,0.01)')}
                >
                  <td style={{ padding: '8px 12px', minWidth: 100, maxWidth: 140 }}>
                    <EditableCell value={c.suite1} onChange={v => updateCase(realIdx, 'suite1', v)} />
                  </td>
                  <td style={{ padding: '8px 12px', minWidth: 100, maxWidth: 140 }}>
                    <EditableCell value={c.suite2 || ''} onChange={v => updateCase(realIdx, 'suite2', v)} />
                  </td>
                  <td style={{ padding: '8px 12px', minWidth: 80, maxWidth: 120 }}>
                    <EditableCell value={c.suite3 || ''} onChange={v => updateCase(realIdx, 'suite3', v)} />
                  </td>
                  <td style={{ padding: '8px 12px', minWidth: 200, maxWidth: 300 }}>
                    <div>
                      <EditableCell value={c.title} onChange={v => updateCase(realIdx, 'title', v)} />
                      {hasWarn && (
                        <div style={{ marginTop: 4, fontSize: 10, color: 'var(--yellow)' }}>
                          ⚠ {c.warnings.join(' · ')}
                        </div>
                      )}
                    </div>
                  </td>
                  <td style={{ padding: '8px 12px' }}>
                    <span className={PRIORITY_MAP[c.priority] || 'badge-p1'}>{c.priority}</span>
                  </td>
                  <td style={{ padding: '8px 12px', minWidth: 100 }}>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
                      {c.tags.map(tag => (
                        <span key={tag} style={{
                          background: 'var(--bg-elevated)', border: '1px solid var(--border)',
                          borderRadius: 3, padding: '1px 6px', fontSize: 10,
                          color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)',
                        }}>{tag}</span>
                      ))}
                    </div>
                  </td>
                  <td style={{ padding: '8px 12px', minWidth: 140, maxWidth: 200 }}>
                    <EditableCell value={c.precondition || ''} onChange={v => updateCase(realIdx, 'precondition', v)} multiline />
                  </td>
                  <td style={{ padding: '8px 12px', minWidth: 200, maxWidth: 300 }}>
                    <EditableCell value={c.steps || ''} onChange={v => updateCase(realIdx, 'steps', v)} multiline />
                  </td>
                  <td style={{ padding: '8px 12px', minWidth: 160, maxWidth: 240 }}>
                    <EditableCell value={c.expected || ''} onChange={v => updateCase(realIdx, 'expected', v)} multiline />
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
        {filteredCases.length === 0 && (
          <div style={{ textAlign: 'center', padding: '60px 24px', color: 'var(--text-muted)' }}>
            没有找到匹配的用例
          </div>
        )}
      </div>
    </div>
  )
}
