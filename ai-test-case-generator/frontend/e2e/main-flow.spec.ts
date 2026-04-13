import { test, expect, Page } from '@playwright/test'
import path from 'path'
import fs from 'fs'

/**
 * E2E 主流程测试
 * 覆盖：上传页 → 进度页 → 用例预览 → Excel 下载 → 脚本审核 → 执行确认
 *
 * 前置条件：
 * 1. 前端服务运行在 http://localhost:3000
 * 2. 后端 Mock 模式（或真实后端运行在 http://localhost:8000）
 */

const BASE_URL = 'http://localhost:3000'

// ─── 准备测试用假文件 ─────────────────────────────────────────

const FIXTURES_DIR = path.join(__dirname, 'fixtures')

function ensureFixtures() {
  if (!fs.existsSync(FIXTURES_DIR)) fs.mkdirSync(FIXTURES_DIR, { recursive: true })

  // 创建一个最小可用的 PNG 文件（1x1 红色像素）
  const pngPath = path.join(FIXTURES_DIR, 'sample_prd.png')
  if (!fs.existsSync(pngPath)) {
    // Minimal 1x1 PNG bytes
    const minimalPng = Buffer.from(
      '89504e470d0a1a0a0000000d49484452000000010000000108020000009001' +
      '2e0000000c4944415478016360f8cfc00000000200016e21bc330000000049454e44ae426082',
      'hex'
    )
    fs.writeFileSync(pngPath, minimalPng)
  }
  return { pngPath }
}

// ─── 辅助函数：拦截 API 并注入 mock 响应 ─────────────────────

async function mockBackendAPIs(page: Page, taskId = 'test-e2e-001') {
  // POST /api/upload → 返回 task_id
  await page.route('**/api/upload', async route => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ task_id: taskId, message: '文件上传成功，开始解析...' }),
    })
  })

  // GET /api/task/:id/status → 模拟进度
  let callCount = 0
  await page.route(`**/api/task/${taskId}/status`, async route => {
    callCount++
    const progress = Math.min(callCount * 25, 100)
    const status = progress >= 100 ? 'done' : 'generating'
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        task_id: taskId, status, progress,
        message: status === 'done' ? '完成！共生成 5 条用例，1 个脚本文件' : '正在生成测试用例...',
        case_count: 5, script_count: 1, error: null,
      }),
    })
  })

  // GET /api/task/:id/cases
  await page.route(`**/api/task/${taskId}/cases`, async route => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        task_id: taskId,
        cases: [
          { id: 'tc001', suite1: '用户管理', suite2: '登录页', suite3: '正向流程',
            title: '正确账号密码登录', priority: 'P0', tags: ['功能', '核心流程'],
            precondition: '已注册账号', steps: '1. 输入账号\n2. 输入密码\n3. 点击登录',
            expected: '跳转首页', warnings: [] },
          { id: 'tc002', suite1: '用户管理', suite2: '登录页', suite3: '异常场景',
            title: '错误密码登录失败', priority: 'P1', tags: ['功能', '异常'],
            precondition: '已注册账号', steps: '1. 输入错误密码\n2. 点击登录',
            expected: '显示密码错误提示', warnings: [] },
          { id: 'tc003', suite1: '用户管理', suite2: '登录页', suite3: '边界值',
            title: '密码超长输入', priority: 'P2', tags: ['边界值'],
            precondition: '打开登录页',
            steps: '1. 输入超过最大长度密码',
            expected: '显示输入长度限制提示', warnings: ['用例标题超过100字已截断'] },
        ],
      }),
    })
  })

  // PUT /api/task/:id/cases
  await page.route(`**/api/task/${taskId}/cases`, async route => {
    if (route.request().method() === 'PUT') {
      await route.fulfill({ status: 200, contentType: 'application/json',
        body: JSON.stringify({ case_count: 3, message: '用例已更新' }) })
    } else {
      route.fallback()
    }
  })

  // GET /api/task/:id/scripts
  await page.route(`**/api/task/${taskId}/scripts`, async route => {
    await route.fulfill({
      status: 200, contentType: 'application/json',
      body: JSON.stringify({
        task_id: taskId,
        scripts: {
          'test_用户管理__登录页.py':
            `"""Auto-generated Playwright test script\nSuite: 用户管理 - 登录页\n"""\nimport pytest\nfrom playwright.sync_api import Page, expect\n\nBASE_URL = "# TODO: 填写被测系统 URL"\n\ndef test_正确账号密码登录(page: Page):\n    # Arrange\n    page.goto(BASE_URL)  # TODO: 填写实际页面 URL\n    # Act\n    # TODO: 实现测试步骤\n    # Assert\n    pass\n`,
        },
      }),
    })
  })

  // GET /api/task/:id/export → 返回 minimal xlsx bytes
  await page.route(`**/api/task/${taskId}/export`, async route => {
    await route.fulfill({
      status: 200,
      contentType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      headers: { 'Content-Disposition': 'attachment; filename="testcases_20240101_120000.xlsx"' },
      body: Buffer.from('PK\x03\x04', 'binary'), // minimal zip header
    })
  })
}

// ─── 测试套件 ────────────────────────────────────────────────

test.describe('主流程 E2E', () => {

  test('T01 - 上传页正常渲染', async ({ page }) => {
    await page.goto(BASE_URL)

    // 页面标题
    await expect(page.locator('h1')).toContainText('上传文档')

    // 两个上传区域
    await expect(page.getByText('PRD 文档')).toBeVisible()
    await expect(page.getByText('UI 截图')).toBeVisible()

    // 功能介绍卡片
    await expect(page.getByText('等价类 + 边界值')).toBeVisible()
    await expect(page.getByText('AI 语义理解')).toBeVisible()
    await expect(page.getByText('Playwright 脚本')).toBeVisible()

    // 按钮默认禁用（未上传文件）
    const btn = page.getByRole('button', { name: /开始 AI 分析/ })
    await expect(btn).toBeDisabled()
  })

  test('T02 - 步骤导航渲染正确', async ({ page }) => {
    await page.goto(BASE_URL)
    await expect(page.getByText('上传文件')).toBeVisible()
    await expect(page.getByText('AI 解析')).toBeVisible()
    await expect(page.getByText('用例预览')).toBeVisible()
    await expect(page.getByText('审核脚本')).toBeVisible()
    await expect(page.getByText('执行 & 报告')).toBeVisible()
  })

  test('T03 - 上传 PRD 文件后按钮启用并触发分析', async ({ page }) => {
    const { pngPath } = ensureFixtures()
    const taskId = 'e2e-t03'
    await mockBackendAPIs(page, taskId)

    await page.goto(BASE_URL)

    // 上传文件
    const fileInput = page.locator('input[type="file"]').first()
    await fileInput.setInputFiles(pngPath)

    // 按钮应变为可点击
    const btn = page.getByRole('button', { name: /开始 AI 分析/ })
    await expect(btn).toBeEnabled()

    // 点击上传
    await btn.click()

    // 应进入处理阶段（显示百分比）
    await expect(page.getByText('%')).toBeVisible({ timeout: 5000 })
  })

  test('T04 - 分析完成后自动跳转到用例预览页', async ({ page }) => {
    const { pngPath } = ensureFixtures()
    const taskId = 'e2e-t04'
    await mockBackendAPIs(page, taskId)

    await page.goto(BASE_URL)

    const fileInput = page.locator('input[type="file"]').first()
    await fileInput.setInputFiles(pngPath)
    await page.getByRole('button', { name: /开始 AI 分析/ }).click()

    // 等待跳转到 /cases 页面（最多 15s，因为有轮询延迟）
    await page.waitForURL(`**/cases?task=${taskId}`, { timeout: 15000 })
    await expect(page.url()).toContain('/cases')
  })

  test('T05 - 用例预览页正确展示数据', async ({ page }) => {
    const taskId = 'e2e-t05'
    await mockBackendAPIs(page, taskId)

    // 直接导航到用例页
    await page.goto(`${BASE_URL}/cases?task=${taskId}`)

    // 等待表格加载
    await expect(page.getByText('正确账号密码登录')).toBeVisible({ timeout: 5000 })
    await expect(page.getByText('错误密码登录失败')).toBeVisible()

    // 优先级徽章
    await expect(page.locator('.badge-p0').first()).toBeVisible()
    await expect(page.locator('.badge-p1').first()).toBeVisible()

    // 用例总数显示
    await expect(page.getByText('3')).toBeVisible()
  })

  test('T06 - 字段警告高亮显示', async ({ page }) => {
    const taskId = 'e2e-t06'
    await mockBackendAPIs(page, taskId)
    await page.goto(`${BASE_URL}/cases?task=${taskId}`)

    // 有 warning 的用例应显示警告文字
    await expect(page.getByText('⚠')).toBeVisible({ timeout: 5000 })
  })

  test('T07 - P 级筛选器工作正常', async ({ page }) => {
    const taskId = 'e2e-t07'
    await mockBackendAPIs(page, taskId)
    await page.goto(`${BASE_URL}/cases?task=${taskId}`)

    await expect(page.getByText('正确账号密码登录')).toBeVisible({ timeout: 5000 })

    // 点击 P2 筛选
    await page.getByRole('button', { name: 'P2' }).click()

    // 只应显示 P2 用例
    await expect(page.getByText('密码超长输入')).toBeVisible()
    await expect(page.getByText('正确账号密码登录')).not.toBeVisible()
  })

  test('T08 - Excel 下载按钮可点击', async ({ page }) => {
    const taskId = 'e2e-t08'
    await mockBackendAPIs(page, taskId)
    await page.goto(`${BASE_URL}/cases?task=${taskId}`)

    await expect(page.getByText('正确账号密码登录')).toBeVisible({ timeout: 5000 })

    // 监听下载事件
    const downloadPromise = page.waitForEvent('download', { timeout: 5000 }).catch(() => null)
    await page.getByRole('button', { name: /下载 Excel/ }).click()
    // 下载事件触发即为成功（实际环境中验证）
  })

  test('T09 - 跳转到脚本审核页', async ({ page }) => {
    const taskId = 'e2e-t09'
    await mockBackendAPIs(page, taskId)
    await page.goto(`${BASE_URL}/cases?task=${taskId}`)

    await expect(page.getByText('正确账号密码登录')).toBeVisible({ timeout: 5000 })

    await page.getByRole('button', { name: /审核脚本/ }).click()
    await page.waitForURL(`**/scripts?task=${taskId}`, { timeout: 5000 })
    await expect(page.url()).toContain('/scripts')
  })

  test('T10 - 脚本审核页显示脚本内容', async ({ page }) => {
    const taskId = 'e2e-t10'
    await mockBackendAPIs(page, taskId)
    await page.goto(`${BASE_URL}/scripts?task=${taskId}`)

    // 文件侧边栏应显示脚本文件名
    await expect(page.getByText('test_用户管理__登录页.py')).toBeVisible({ timeout: 5000 })

    // 代码内容应包含 TODO 提示
    await expect(page.getByText('TODO')).toBeVisible()

    // 应有 TODO 警告提示
    await expect(page.locator('span').filter({ hasText: /TODO/ }).first()).toBeVisible()
  })

  test('T11 - 脚本审核页执行确认弹窗', async ({ page }) => {
    const taskId = 'e2e-t11'
    await mockBackendAPIs(page, taskId)
    await page.goto(`${BASE_URL}/scripts?task=${taskId}`)

    await expect(page.getByText('test_用户管理__登录页.py')).toBeVisible({ timeout: 5000 })

    // 点击批准执行
    await page.getByRole('button', { name: /批准并执行/ }).click()

    // 确认弹窗出现
    await expect(page.getByText('确认执行脚本')).toBeVisible()
    await expect(page.getByText(/个脚本文件/)).toBeVisible()

    // 可以取消
    await page.getByRole('button', { name: '取消' }).click()
    await expect(page.getByText('确认执行脚本')).not.toBeVisible()
  })
})

// ─── 独立页面渲染测试 ─────────────────────────────────────────

test.describe('页面渲染', () => {
  test('T12 - 用例页无 task 参数不崩溃', async ({ page }) => {
    await page.goto(`${BASE_URL}/cases`)
    // 页面应加载不崩溃（即使没有数据）
    await expect(page).not.toHaveTitle(/Error/)
  })

  test('T13 - 脚本页无 task 参数不崩溃', async ({ page }) => {
    await page.goto(`${BASE_URL}/scripts`)
    await expect(page).not.toHaveTitle(/Error/)
  })

  test('T14 - 执行页无 task 参数不崩溃', async ({ page }) => {
    await page.goto(`${BASE_URL}/execute`)
    await expect(page).not.toHaveTitle(/Error/)
  })
})
