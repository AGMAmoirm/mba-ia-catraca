import {spawnSync} from 'node:child_process'
import {existsSync, readFileSync} from 'node:fs'
const task = process.argv[2]
// Sub-rede: por padrão o Docker escolhe. Se SUBNET estiver no ambiente ou no .env local
// (não versionado), o override compose.subnet.yaml fixa a faixa (ex.: pools esgotados ou VPN).
const local = existsSync('.env') ? readFileSync('.env','utf8').match(/^SUBNET=(.+)$/m)?.[1].trim() : undefined
const subnet = process.env.SUBNET || local
const files = subnet ? ['-f','compose.yaml','-f','compose.subnet.yaml'] : []
// Gates: lint (ruff, versão travada em requirements-dev.txt) e testes unittest em base temporária.
const gates = 'ruff check . && python -m unittest -v'
const args = {
  up:['up','--build','--wait'],
  down:['down','--remove-orphans'],
  gates:['run','--build','--rm','--no-deps','-e','DB=/tmp/tests.db','web','sh','-c',gates]
}[task]
if (!Array.isArray(args)) throw Error('Use up, down ou gates')
process.exitCode = spawnSync('docker',['compose',...files,...args],{stdio:'inherit',
  env:{...process.env, ...(subnet ? {SUBNET: subnet} : {})}}).status ?? 1
