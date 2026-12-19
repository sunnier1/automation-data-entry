const modal=document.getElementById('passwordModal');
const userId=document.getElementById('userId'), password=document.getElementById('password');
const errorBox=document.getElementById('loginError');
document.querySelectorAll('.identity-card').forEach(card=>card.addEventListener('click',()=>{
 userId.value=card.dataset.user; document.getElementById('modalTitle').textContent='Masuk sebagai '+card.dataset.name;
 errorBox.textContent=''; password.value=''; modal.hidden=false; setTimeout(()=>password.focus(),50);
}));
function closeLogin(){modal.hidden=true;}
document.getElementById('closeModal').addEventListener('click',closeLogin);
modal.addEventListener('click',e=>{if(e.target===modal)closeLogin();});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeLogin();});
document.getElementById('togglePassword').addEventListener('click',()=>{password.type=password.type==='password'?'text':'password';});
document.getElementById('loginForm').addEventListener('submit',async e=>{
 e.preventDefault(); const btn=document.getElementById('loginSubmit'); btn.disabled=true; btn.textContent='Memeriksa...'; errorBox.textContent='';
 try{const res=await fetch('login.php',{method:'POST',body:new FormData(e.currentTarget)});const data=await res.json();
 if(data.success) location.href=data.redirect; else errorBox.textContent=data.message||'Login gagal.';
 }catch(err){errorBox.textContent='Tidak dapat menghubungi server.';}
 finally{btn.disabled=false;btn.innerHTML='Masuk ke Dashboard <span>→</span>';}
});
