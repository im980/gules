import React from 'react';
import Joyride from 'react-joyride';

const Tour = ({ run, setRun }) => {
  const steps = [
    {
      target: '.dashboard-welcome',
      content: 'ده الـDashboard — هنا هتشوف الأجهزة المختصرة.',
      placement: 'bottom',
    },
    {
      target: '.device-list-table',
      content: 'لو ضغطت على أي جهاز هتفتح لوحة التفاصيل (سيتم تنفيذها لاحقًا).',
      placement: 'bottom',
    },
    {
      target: '.limit-button-example',
      content: 'عشان تحط حد سرعة اضغط Limit.',
      placement: 'right',
    },
    {
      target: '.block-button-example',
      content: 'لو محتاج تمنع أي جهاز اضغط Block.',
      placement: 'right',
    },
    {
      target: '.sidebar-logs-link',
      content: 'لو عايز ترجّع أي حاجة من Logs إجى هنا.',
      placement: 'right',
    },
  ];

  return (
    <Joyride
      steps={steps}
      run={run}
      continuous
      showProgress
      showSkipButton
      callback={({ status }) => {
        if (['finished', 'skipped'].includes(status)) {
          setRun(false);
        }
      }}
      styles={{
        options: {
          arrowColor: '#FFFFFF',
          backgroundColor: '#FFFFFF',
          primaryColor: '#275EFE',
          textColor: '#333333',
          zIndex: 1000,
        },
      }}
    />
  );
};

export default Tour;
