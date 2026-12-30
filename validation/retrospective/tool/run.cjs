// Read only the local project program. Keep optional input and aggregates on
// stdin/stdout so that the private comparison records need no temporary file.
const fs=require('node:fs'), path=require('node:path'),vm=require('node:vm')
const html=fs.readFileSync(path.resolve(__dirname,'../../../Review.html'),'utf8')
const script=html.split('<script id="engine">')[1].split('</script>')[0]
const api=vm.runInNewContext(script+'\n;engine()')
const inputs=JSON.parse(fs.readFileSync(0,'utf8'))
const out=inputs.map(({rows,extended,direction})=>{
  const csv=[extended?api.extended:api.core,...rows.map(r=>r.join(','))].join('\n')
  return api.run(csv,direction)
})
process.stdout.write(JSON.stringify(out))
