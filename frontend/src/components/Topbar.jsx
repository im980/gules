import React from 'react';

const Topbar = ({ onStartTour }) => {
  return (
    <header className="bg-card-bg shadow-sm h-16 flex items-center justify-between px-6">
      <div className="flex items-center gap-4">
        {/* Placeholder for Logo */}
        <svg xmlns="http://www.w3.org/2000/svg" className="h-8 w-8 text-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 11c0-3.866-3.134-7-7-7S-2 7.134-2 11s3.134 7 7 7 7-3.134 7-7zM12 11h10M12 4V2m0 18v-2m8.6-6.4l1.4-1.4M3.4 19.6l1.4-1.4" />
        </svg>
        <h1 className="text-xl font-bold text-gray-800">NetGuard</h1>
        <span className="text-gray-500 text-sm">Main Network</span>
      </div>
      <div className="flex items-center gap-4">
        <button onClick={onStartTour} className="text-gray-600 hover:text-primary transition-colors flex items-center gap-2">
          {/* Guided Tour Icon (Question Mark Circle) */}
          <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.228 9.049c.548-1.562 2.14-2.55 3.772-2.55s3.224.988 3.772 2.55c.48.138.932.32 1.352.543l.001.001c.42.223.803.483 1.143.774.34.29.63.61.864.95.234.34.41.704.526 1.08.115.377.17.76.17 1.146s-.055.77-.17 1.146c-.116.376-.292.74-.526 1.08a4.992 4.992 0 01-2.007 1.724c-.42.223-.803.483-1.143.774l-.001.001c-.42.223-.872.405-1.352.543-.548 1.562-2.14 2.55-3.772 2.55s-3.224-.988-3.772-2.55c-.48-.138-.932-.32-1.352-.543l-.001-.001c-.42-.223-.803-.483-1.143-.774a4.992 4.992 0 01-2.007-1.724c-.234-.34-.41-.704-.526-1.08-.115-.377-.17-.76-.17-1.146s.055-.77.17-1.146c.116-.376.292-.74.526-1.08.34-.29.63-.61.864-.95.234-.34.41-.704.526-1.08.115-.377.17-.76.17-1.146s-.055-.77-.17-1.146z" />
          </svg>
          <span className="hidden sm:block">جولة سريعة</span>
        </button>
        <button className="text-gray-600 hover:text-primary transition-colors">
          {/* Profile/Logout Icon (User Circle) */}
          <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5.121 17.804A10.001 10.001 0 0112 7c2.755 0 5.255 1.116 7.071 2.93m-14.142 7.874A10.001 10.001 0 0112 17c2.755 0 5.255-1.116 7.071-2.93m-14.142 0A9.953 9.953 0 017 12c0-2.755 1.116-5.255 2.93-7.071m0 14.142A9.953 9.953 0 0117 12c0-2.755-1.116-5.255-2.93-7.071" />
          </svg>
        </button>
      </div>
    </header>
  );
};

export default Topbar;
