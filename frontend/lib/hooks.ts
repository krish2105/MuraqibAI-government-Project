"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "./store";

/** Redirects to /login once the store has hydrated and there's no token. */
export function useRequireAuth() {
  const router = useRouter();
  const { token, hydrated } = useAuth();
  useEffect(() => {
    if (hydrated && !token) router.replace("/login");
  }, [hydrated, token, router]);
  return { ready: hydrated && !!token, hydrated };
}
