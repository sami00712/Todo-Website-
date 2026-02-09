// frontend/src/app/register/page.tsx
'use client';

import RegisterForm from '../../components/RegisterForm';
import Header from '../../components/Header';

export default function RegisterPage() {
  return (
    <>
      <Header />
      <main className="min-h-[calc(100vh-4rem)] flex items-center justify-center bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800 p-4">
        <div className="w-full max-w-md">
          <RegisterForm />
        </div>
      </main>
    </>
  );
}