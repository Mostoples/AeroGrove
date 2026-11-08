import {
  auth, db, ref, update, serverTimestamp, errMsg, onAuthStateChanged, signInWithEmailAndPassword,
  createUserWithEmailAndPassword, updateProfile, GoogleAuthProvider, signInWithPopup,
  sendPasswordResetEmail, setPersistence, browserLocalPersistence, browserSessionPersistence
} from './firebase.js';

const $ = s => document.querySelector(s);
let mode = new URLSearchParams(location.search).get('mode') === 'daftar' ? 'daftar' : 'masuk';
let busy = false;

function setMode(m) {
  mode = m;
  document.querySelectorAll('.tabs button').forEach(b => b.classList.toggle('active', b.dataset.tab === m));
  const reg = m === 'daftar';
  $('#fName').hidden = !reg; $('#fRole').hidden = !reg; $('#extras').style.display = reg ? 'none' : 'flex';
  $('#title').textContent = reg ? 'Buat akun baru' : 'Selamat datang kembali';
  $('#subtitle').textContent = reg ? 'Bergabung untuk memantau modul AeroGrove.' : 'Masuk untuk membuka dashboard AeroGrove.';
  $('#submit').textContent = reg ? 'Daftar' : 'Masuk';
  $('#pw').autocomplete = reg ? 'new-password' : 'current-password';
  msg('');
}
function msg(text, type = 'err') { const m = $('#msg'); m.textContent = text; m.className = 'msg ' + (text ? type : ''); }
function loading(on) { busy = on; $('#submit').disabled = on; $('#submit').style.opacity = on ? .7 : 1; if (on) $('#submit').textContent = 'Memproses…'; else setMode(mode); }

document.querySelectorAll('.tabs button').forEach(b => b.onclick = () => setMode(b.dataset.tab));
$('#togglePw').onclick = () => { const p = $('#pw'); p.type = p.type === 'password' ? 'text' : 'password'; $('#togglePw').textContent = p.type === 'password' ? 'Lihat' : 'Sembunyi'; };
setMode(mode);

async function saveProfile(user, extra = {}) {
  try {
    await update(ref(db, `users/${user.uid}/profile`), {
      name: extra.name || user.displayName || user.email.split('@')[0],
      email: user.email, lastLogin: serverTimestamp(), ...('role' in extra ? { role: extra.role } : {})
    });
  } catch (e) { console.warn('profil tidak tersimpan', e); }
}

$('#form').addEventListener('submit', async e => {
  e.preventDefault();
  if (busy) return;
  const email = $('#email').value.trim(), pw = $('#pw').value;
  if (!email || !pw) return msg('Email dan kata sandi wajib diisi.');
  if (mode === 'daftar' && !$('#name').value.trim()) return msg('Nama lengkap wajib diisi.');
  loading(true);
  try {
    await setPersistence(auth, $('#remember').checked || mode === 'daftar' ? browserLocalPersistence : browserSessionPersistence);
    if (mode === 'daftar') {
      const name = $('#name').value.trim();
      const { user } = await createUserWithEmailAndPassword(auth, email, pw);
      await updateProfile(user, { displayName: name });
      await saveProfile(user, { name, role: $('#role').value });
    } else {
      const { user } = await signInWithEmailAndPassword(auth, email, pw);
      await saveProfile(user);
    }
    location.href = 'app.html';
  } catch (err) { loading(false); msg(errMsg(err)); }
});

$('#google').onclick = async () => {
  try {
    const { user } = await signInWithPopup(auth, new GoogleAuthProvider());
    await saveProfile(user);
    location.href = 'app.html';
  } catch (err) { msg(errMsg(err)); }
};

$('#forgot').onclick = async e => {
  e.preventDefault();
  const email = $('#email').value.trim();
  if (!email) return msg('Isi email terlebih dahulu, lalu klik "Lupa kata sandi?".');
  try { await sendPasswordResetEmail(auth, email); msg('Tautan reset kata sandi telah dikirim ke ' + email, 'ok'); }
  catch (err) { msg(errMsg(err)); }
};

onAuthStateChanged(auth, u => { if (u && !busy) location.href = 'app.html'; });
