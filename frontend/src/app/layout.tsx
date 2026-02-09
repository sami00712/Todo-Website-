// frontend/src/app/layout.tsx
import { AuthProvider } from '../context/AuthContext';
import Footer from '../components/Footer';
import './globals.css';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen flex flex-col bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800 text-gray-900 dark:text-gray-100">
        <div className="flex-grow">
          <AuthProvider>
            {children}
          </AuthProvider>
        </div>
        <Footer />
      </body>
    </html>
  );
}