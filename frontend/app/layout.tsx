import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Interview Preparation Agent",
  description: "Get personalized interview preparation based on your resume, job description, and company research",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
