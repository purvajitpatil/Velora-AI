"use client";

import React from "react";
import { SignupForm } from "@/components/auth/SignupForm";
import { ThemeToggle } from "@/components/ui/ThemeToggle";
import Link from "next/link";

export default function SignupPage() {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="flex items-center justify-between border-b border-border px-6 py-4">
        <Link href="/" className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-sm font-bold text-white">
            V
          </div>
          <span className="font-semibold">Velora AI</span>
        </Link>
        <ThemeToggle />
      </header>
      <div className="flex flex-1 items-center justify-center p-6">
        <SignupForm />
      </div>
    </div>
  );
}
