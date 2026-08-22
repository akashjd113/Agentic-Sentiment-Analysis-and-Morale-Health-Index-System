import "./globals.css";

export const metadata = {
  title: "Agentic Morale Health Index",
  description:
    "AI-powered sentiment analysis, emotion detection and morale intelligence",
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