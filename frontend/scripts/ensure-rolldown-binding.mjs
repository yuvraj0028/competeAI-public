// Work around npm's optional-dependency bug (npm/cli#4828): a fresh `npm install`
// can silently skip @rolldown/binding-* and break `vite` with "Cannot find native binding".
import { existsSync, readdirSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

const root = dirname(dirname(fileURLToPath(import.meta.url)))
const rolldownDir = join(root, 'node_modules', '@rolldown')

const hasBinding = existsSync(rolldownDir)
  && readdirSync(rolldownDir).some((name) => name.startsWith('binding-'))

if (!hasBinding) {
  console.log('Installing missing optional native binding for Vite/Rolldown...')
  const npm = process.platform === 'win32' ? 'npm.cmd' : 'npm'
  execFileSync(
    npm,
    ['install', '--include=optional', '--ignore-scripts', '--no-audit', '--no-fund'],
    { cwd: root, stdio: 'inherit', shell: process.platform === 'win32' },
  )
}
