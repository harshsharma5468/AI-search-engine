import "./globals.css";

export const metadata = {
  title: "AI Search Engine",
  description: "Production-ready AI search engine with RAG",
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
