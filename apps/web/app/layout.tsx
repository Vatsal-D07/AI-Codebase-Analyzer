import './globals.css';

import type { Metadata } from 'next';
import type { ReactNode } from 'react';


export const metadata: Metadata = {
  title: 'AI Codebase Assistant',
  description: 'Upload or connect a repository and start understanding it with AI.',
};


export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
