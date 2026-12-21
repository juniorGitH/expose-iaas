import { chromium } from 'playwright'
import { mkdirSync } from 'node:fs'
import { join } from 'node:path'

const out = 'C:/Users/Emman/expose-iaas/data/runtime/screenshots'
mkdirSync(out, { recursive: true })

const browser = await chromium.launch({ channel: 'msedge', headless: true })
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } })

async function shot(name) {
  await page.screenshot({ path: join(out, `${name}.png`), fullPage: true })
}

async function expectText(text) {
  await page.getByText(text, { exact: false }).first().waitFor({ state: 'visible', timeout: 15000 })
}

await page.goto('http://localhost:8080/', { waitUntil: 'networkidle' })
await expectText('Qui patch')
await shot('01-portail')

await page.goto('http://localhost:8080/sources.html', { waitUntil: 'networkidle' })
await expectText('Sources du comparatif')
await expectText('16,99')
await expectText('12,51')
await shot('02-sources')

await page.goto('http://localhost:8080/slides.html', { waitUntil: 'networkidle' })
await expectText('contrat de responsabilité')
await page.keyboard.press('ArrowRight')
await expectText('NIST SP 800-145')
await shot('02-slides')

await page.goto('http://localhost:8000/', { waitUntil: 'networkidle' })
await expectText('Connexion tenant')
await page.selectOption('select[name="tenant"]', 'campus-a')
await page.fill('input[name="email"]', 'alice@campus-a.local')
await page.fill('input[name="password"]', 'DemoPass123!')
await page.click('button[type="submit"]')
await expectText('Campus A')
await shot('03-saas-dashboard')

await page.goto('http://localhost:8000/app/tco', { waitUntil: 'networkidle' })
await expectText('Estimateur de TCO')
await expectText('12.51')
await expectText('Hetzner CPX22')
await expectText('Sources consultées le 21 décembre 2026')
await page.selectOption('select[name="scenario_id"]', 'S1')
await Promise.all([
  page.waitForLoadState('networkidle'),
  page.getByRole('button', { name: 'Calculer et enregistrer dans ce tenant' }).click(),
])
await expectText('Résultat S1')
await expectText('TCO 12 mois')
await expectText('579.18')
await expectText('18.77')
await shot('04-saas-tco')

await page.goto('http://localhost:8000/app/isolation', { waitUntil: 'networkidle' })
await expectText('Isolation conforme')
await expectText('iaas-compute-lab')
const isolation = await page.content()
if (isolation.includes('campus-b-sandbox')) {
  throw new Error('Fuite tenant: campus-b-sandbox visible pour Alice')
}
await shot('05-saas-isolation')

await Promise.all([
  page.waitForLoadState('networkidle'),
  page.getByRole('button', { name: 'Déconnexion' }).click(),
])
await expectText('Connexion tenant')
await page.selectOption('select[name="tenant"]', 'campus-b')
await page.fill('input[name="email"]', 'bob@campus-b.local')
await page.fill('input[name="password"]', 'DemoPass123!')
await page.click('button[type="submit"]')
await expectText('Campus B')
await page.goto('http://localhost:8000/app/inventory', { waitUntil: 'networkidle' })
await expectText('campus-b-sandbox')
await expectText('16.99')
await shot('05b-campus-b-inventory')

await page.goto('http://localhost:8000/survey', { waitUntil: 'networkidle' })
await expectText('Bloc A')
await shot('06-survey')

await page.goto('http://localhost:8001/', { waitUntil: 'networkidle' })
await expectText('Mini-PaaS')
await page.fill('input[name="token"]', 'paas_lab_token_change_me')
await page.click('button[type="submit"]')
await expectText('Déployer une application')
await expectText('hello-iaas')
await shot('07-paas')

await page.goto('http://localhost:8100/', { waitUntil: 'networkidle' })
await expectText('mini-PaaS')
await shot('08-hello-iaas')

await page.setViewportSize({ width: 390, height: 844 })
await page.goto('http://localhost:8080/', { waitUntil: 'networkidle' })
await expectText('Qui patch')
await shot('09-portail-mobile')

await browser.close()
console.log('UI_OK', out)
