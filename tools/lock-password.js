// Sets the password for the locked report. Usage: node lock-password.js <key file> <password file> <out folder>. Keep both files OUT of the repo.
const fs=require("fs"),c=require("crypto"),[,,kf,pf,out]=process.argv,A="abcdefghjkmnpqrstuvwxyz23456789",I=1e6;
if(!fs.existsSync(pf))fs.writeFileSync(pf,[0,1,2].map(()=>[0,1,2,3].map(()=>A[c.randomInt(A.length)]).join("")).join("-"),{mode:0o600});
const pw=fs.readFileSync(pf,"utf8").toLowerCase().replace(/[^a-z0-9]/g,""),s=c.randomBytes(16),v=c.randomBytes(12);
const e=c.createCipheriv("aes-256-gcm",c.pbkdf2Sync(pw,s,I,32,"sha256"),v),w=Buffer.concat([e.update(Buffer.from(fs.readFileSync(kf,"utf8").trim(),"base64url")),e.final(),e.getAuthTag()]);
fs.writeFileSync(`${out}/key.json`,JSON.stringify({s:s.toString("base64"),i:I,v:v.toString("base64"),w:w.toString("base64")}));console.log("password length",pw.length);
