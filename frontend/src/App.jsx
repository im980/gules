import React, { useState, useEffect } from 'react';
import Topbar from './components/Topbar';
import Sidebar from './components/Sidebar';
import DeviceList from './components/DeviceList';
import Tour from './components/Tour';
import { login, getCurrentUser } from './services/api';

function LoginForm({ onLoginSuccess }) {
  // ... (same as before)
}

function OnboardingModal({ onStartTour, onDismiss }) {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-card-bg p-8 rounded-lg shadow-lg text-center max-w-sm">
        <h2 className="text-2xl font-bold mb-4">أهلاً! 👋</h2>
        <p className="text-gray-600 mb-6">
          أنا NetGuard — مساعد شبكة بسيط وسهل. هعرفك ازاي تشوف الأجهزة المتصلة، تحدد سرعة الانترنت لكل جهاز، وتتحكم في الوصول.
        </p>
        <div className="flex justify-center gap-4">
          <button onClick={onStartTour} className="bg-primary text-white px-6 py-2 rounded-lg">
            جولة سريعة
          </button>
          <button onClick={onDismiss} className="bg-gray-200 text-gray-800 px-6 py-2 rounded-lg">
            خلاص، بعدين
          </button>
        </div>
      </div>
    </div>
  );
}

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [runTour, setRunTour] = useState(false);
  const [showOnboarding, setShowOnboarding] = useState(false);

  useEffect(() => {
    const checkAuth = async () => {
      try {
        await getCurrentUser();
        setIsAuthenticated(true);
        // Check if it's the user's first visit
        const hasVisited = localStorage.getItem('hasVisitedNetGuard');
        if (!hasVisited) {
          setShowOnboarding(true);
          localStorage.setItem('hasVisitedNetGuard', 'true');
        }
      } catch {
        setIsAuthenticated(false);
      }
    };
    checkAuth();
  }, []);

  const handleStartTour = () => {
    setShowOnboarding(false);
    setRunTour(true);
  };

  const handleDismissOnboarding = () => {
    setShowOnboarding(false);
  };

  if (!isAuthenticated) {
    return <LoginForm onLoginSuccess={() => {
      setIsAuthenticated(true);
      const hasVisited = localStorage.getItem('hasVisitedNetGuard');
      if (!hasVisited) {
        setShowOnboarding(true);
        localStorage.setItem('hasVisitedNetGuard', 'true');
      }
    }} />;
  }

  return (
    <div className="flex h-screen bg-neutral-bg font-sans" dir="rtl">
      <Tour run={runTour} setRun={setRunTour} />
      {showOnboarding && <OnboardingModal onStartTour={handleStartTour} onDismiss={handleDismissOnboarding} />}

      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Topbar onStartTour={() => setRunTour(true)} />
        <main className="flex-1 p-8">
          <h1 className="text-2xl font-bold dashboard-welcome">Dashboard</h1>
          <p className="text-gray-600 mt-2">
            A summary of your network devices.
          </p>
          <DeviceList />
        </main>
      </div>
    </div>
  )
}

export default App
