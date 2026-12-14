import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const compatDir = path.resolve(__dirname, '..', 'node_modules', 'es-toolkit', 'compat')

const CJS_RE = /module\.exports\s*=\s*require\(['"](.+?)['"]\)\.(\w+)/

let patched = 0
let skipped = 0

if (!fs.existsSync(compatDir)) {
  console.warn(`es-toolkit/compat not found at ${compatDir}`)
  process.exit(0)
}

for (const entry of fs.readdirSync(compatDir)) {
  if (!entry.endsWith('.js')) continue

  const filePath = path.join(compatDir, entry)
  const content = fs.readFileSync(filePath, 'utf-8').trim()

  // Skip if already ESM (no module.exports)
  const match = content.match(CJS_RE)
  if (!match) {
    skipped++
    continue
  }

  const [_, requirePath, exportName] = match
  const mjsPath = requirePath.replace(/\.js$/, '.mjs')
  const code = `export { ${exportName} as default } from '${mjsPath}';\n`
  fs.writeFileSync(filePath, code, 'utf-8')
  patched++
}

console.log(`Patched ${patched} es-toolkit compat files to ESM (${skipped} already ESM)`)
