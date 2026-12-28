import type { Metadata } from "next";
import localFont from "next/font/local";
import Link from "next/link";
import type { ReactNode } from "react";
import "./globals.css";

const anton = localFont({ src: "../../public/fonts/Anton-Regular.ttf", variable: "--font-anton" });

export const metadata: Metadata = {
  title: "Never Erased — Shorts Engine",
  description: "Generate silent stickman motivation shorts: templates, live preview and MP4 export.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={anton.variable}>
      <body className="min-h-screen bg-neutral-950 text-neutral-100 antialiased">
        <header className="flex items-center gap-4 border-b border-neutral-800 px-5 py-3">
          <Link href="/" className="font-display text-2xl uppercase tracking-wide">
            Never <span className="text-orange-500">Erased</span>
          </Link>
          <span className="hidden text-sm text-neutral-500 sm:block">Shorts engine</span>
          <nav className="ml-auto flex gap-4 text-sm font-semibold text-neutral-300">
            <Link href="/" className="hover:text-orange-400">Studio</Link>
            <Link href="/playbook" className="hover:text-orange-400">Playbook</Link>
          </nav>
        </header>
        <main className="mx-auto max-w-[1500px] p-4 sm:p-5">{children}</main>
      </body>
    </html>
  );
}
