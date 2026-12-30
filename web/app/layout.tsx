import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "DevRel Expert — aligned on Nugen",
  description: "A domain-aligned DevRel expert model built on the Nugen API.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
