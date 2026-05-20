import { initializeApp } from "firebase/app"
import { getAnalytics, isSupported } from "firebase/analytics"
import { getAuth, GithubAuthProvider, GoogleAuthProvider } from "firebase/auth"

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY ?? "AIzaSyC4ge1L5dJ8nigG7j6Atg9bOiK61AYlrBw",
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN ?? "rozgar24x7-6bc7a.firebaseapp.com",
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID ?? "rozgar24x7-6bc7a",
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET ?? "rozgar24x7-6bc7a.firebasestorage.app",
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID ?? "415423111443",
  appId: import.meta.env.VITE_FIREBASE_APP_ID ?? "1:415423111443:web:413c02d441c934f482bae6",
  measurementId: import.meta.env.VITE_FIREBASE_MEASUREMENT_ID ?? "G-4VDTLLBZN4",
}

export const firebaseApp = initializeApp(firebaseConfig)
export const auth = getAuth(firebaseApp)
export const googleProvider = new GoogleAuthProvider()
export const githubProvider = new GithubAuthProvider()

if (typeof window !== "undefined") {
  isSupported()
    .then((supported) => {
      if (supported) {
        getAnalytics(firebaseApp)
      }
    })
    .catch(() => {
      // Ignore analytics setup issues in local/dev environments.
    })
}
