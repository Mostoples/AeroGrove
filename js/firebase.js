// Firebase (modular SDK via CDN) — AeroGrove
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js";
import {
  getAuth, onAuthStateChanged, signInWithEmailAndPassword, createUserWithEmailAndPassword,
  updateProfile, signOut, GoogleAuthProvider, signInWithPopup, sendPasswordResetEmail,
  setPersistence, browserLocalPersistence, browserSessionPersistence
} from "https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js";
import {
  getDatabase, ref, set, push, remove, onValue, update, serverTimestamp, query, limitToLast
} from "https://www.gstatic.com/firebasejs/10.12.2/firebase-database.js";

const firebaseConfig = {
  apiKey: "AIzaSyCyiNCpirJDvxl9tO_4PKyZGy0IUn3P9IA",
  authDomain: "aero-grove.firebaseapp.com",
  databaseURL: "https://aero-grove-default-rtdb.firebaseio.com",
  projectId: "aero-grove",
  storageBucket: "aero-grove.firebasestorage.app",
  messagingSenderId: "591385372720",
  appId: "1:591385372720:web:3eae1d6e5f257ddd1c65f5"
};

export const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const db = getDatabase(app);
export {
  onAuthStateChanged, signInWithEmailAndPassword, createUserWithEmailAndPassword, updateProfile,
  signOut, GoogleAuthProvider, signInWithPopup, sendPasswordResetEmail, setPersistence,
  browserLocalPersistence, browserSessionPersistence,
  ref, set, push, remove, onValue, update, serverTimestamp, query, limitToLast
};

// Pesan error Firebase dalam Bahasa Indonesia
export function errMsg(e) {
  const m = {
    'auth/invalid-email': 'Format email tidak valid.',
    'auth/user-not-found': 'Akun tidak ditemukan.',
    'auth/wrong-password': 'Kata sandi salah.',
    'auth/invalid-credential': 'Email atau kata sandi salah.',
    'auth/email-already-in-use': 'Email sudah terdaftar. Silakan masuk.',
    'auth/weak-password': 'Kata sandi minimal 6 karakter.',
    'auth/too-many-requests': 'Terlalu banyak percobaan. Coba lagi nanti.',
    'auth/popup-closed-by-user': 'Jendela login Google ditutup.',
    'auth/network-request-failed': 'Koneksi internet bermasalah.',
    'auth/unauthorized-domain': 'Domain ini belum diizinkan di Firebase Auth.'
  };
  return m[e && e.code] || (e && e.message) || 'Terjadi kesalahan.';
}
