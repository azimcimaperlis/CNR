// Locks a PDF for the public site: AES-256-GCM, split in parts. Usage: node lock-report.js <report.pdf> <out folder> <key file, kept OUT of the repo>
const fs=require("fs"),c=require("crypto"),[,,src,out,kf]=process.argv,N=8;
const key=fs.existsSync(kf)?Buffer.from(fs.readFileSync(kf,"utf8").trim(),"base64url"):c.randomBytes(32);
if(!fs.existsSync(kf))fs.writeFileSync(kf,key.toString("base64url"),{mode:0o600});
const b=fs.readFileSync(src),z=Math.ceil(b.length/N);
for(let i=0;i<N;i++){const iv=c.randomBytes(12),e=c.createCipheriv("aes-256-gcm",key,iv);e.setAAD(Buffer.from(`cnr:${i}/${N}`));fs.writeFileSync(`${out}/p${i}.bin`,Buffer.concat([iv,e.update(b.subarray(i*z,(i+1)*z)),e.final(),e.getAuthTag()]))}
console.log("locked",b.length,"bytes in",N,"parts");
