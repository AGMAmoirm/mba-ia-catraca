import {spawnSync} from 'node:child_process'
const task = process.argv[2]
const args = {
  up:['up','--build','--wait'],
  down:['down','--remove-orphans'],
  gates:['run','--build','--rm','--no-deps','-e','DB=/tmp/tests.db','web','python','-m','unittest','-v']
}[task]
if (!Array.isArray(args)) throw Error('Use up, down ou gates')
process.exitCode = spawnSync('docker',['compose',...args],{stdio:'inherit'}).status ?? 1
