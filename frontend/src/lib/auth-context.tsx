"use client"

import React, { createContext, useContext, useEffect, useState } from "react"
import {
  createUserWithEmailAndPassword,
  onAuthStateChanged,
  signInWithEmailAndPassword,
  signInWithPopup,
  signOut as firebaseSignOut,
  updateProfile,
  type User as FirebaseUser,
} from "firebase/auth"
import { auth, githubProvider, googleProvider } from "@/lib/firebase"

type User = { uid: string; name: string; email: string; avatar: string } | null

interface AuthContextType {
  user: User
  isLoading: boolean
  signIn: (email: string, password: string) => Promise<void>
  signUp: (name: string, email: string, password: string) => Promise<void>
  signInWithGoogle: () => Promise<void>
  signInWithGithub: () => Promise<void>
  signOut: () => Promise<void>
  showModal: boolean
  openModal: () => void
  closeModal: () => void
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  isLoading: true,
  signIn: async () => {},
  signUp: async () => {},
  signInWithGoogle: async () => {},
  signInWithGithub: async () => {},
  signOut: async () => {},
  showModal: false,
  openModal: () => {},
  closeModal: () => {},
})

export function useAuth() {
  return useContext(AuthContext)
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)

  const mapUser = (firebaseUser: FirebaseUser | null): User => {
    if (!firebaseUser?.email) {
      return null
    }

    const email = firebaseUser.email
    const name = firebaseUser.displayName || email.split("@")[0]
    const avatar = firebaseUser.photoURL || `https://api.dicebear.com/7.x/notionists/svg?seed=${encodeURIComponent(email)}`

    const uid = firebaseUser.uid
    return { uid, name, email, avatar }
  }

  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, (firebaseUser) => {
      setUser(mapUser(firebaseUser))
      setIsLoading(false)
    })

    return unsubscribe
  }, [])

  const signIn = async (email: string, password: string) => {
    await signInWithEmailAndPassword(auth, email, password)
    setShowModal(false)
  }

  const signUp = async (name: string, email: string, password: string) => {
    const credentials = await createUserWithEmailAndPassword(auth, email, password)

    if (name.trim()) {
      await updateProfile(credentials.user, { displayName: name.trim() })
      setUser({
        uid: credentials.user.uid,
        name: name.trim(),
        email,
        avatar: credentials.user.photoURL || `https://api.dicebear.com/7.x/notionists/svg?seed=${encodeURIComponent(email)}`,
      })
    }

    setShowModal(false)
  }

  const signInWithGoogle = async () => {
    await signInWithPopup(auth, googleProvider)
    setShowModal(false)
  }

  const signInWithGithub = async () => {
    await signInWithPopup(auth, githubProvider)
    setShowModal(false)
  }

  const signOut = async () => {
    await firebaseSignOut(auth)
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        signIn,
        signUp,
        signInWithGoogle,
        signInWithGithub,
        signOut,
        showModal,
        openModal: () => setShowModal(true),
        closeModal: () => setShowModal(false),
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}
