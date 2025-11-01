import React, { useState, useEffect } from 'react';
import { getDevices } from '../services/api';

const DeviceList = () => {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchDevices = async () => {
      try {
        const response = await getDevices();
        setDevices(response.data);
      } catch (err) {
        setError('Failed to fetch devices. Are you logged in?');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchDevices();
  }, []);

  if (loading) return <div>Loading devices...</div>;
  if (error) return <div className="text-danger">{error}</div>;

  return (
    <div className="device-list-table bg-card-bg p-6 rounded-lg shadow-sm mt-8">
      <h2 className="text-xl font-semibold mb-4">Devices</h2>
      <div className="overflow-x-auto">
        <table className="w-full text-left">
          <thead>
            <tr className="border-b">
              <th className="p-4">Hostname</th>
              <th className="p-4">IP Address</th>
              <th className="p-4">MAC Address</th>
              <th className="p-4">Status</th>
              <th className="p-4">Actions</th>
            </tr>
          </thead>
          <tbody>
            {devices.map((device, index) => (
              <tr key={device.id} className="border-b hover:bg-neutral-bg">
                <td className="p-4">{device.hostname}</td>
                <td className="p-4">{device.ip_address}</td>
                <td className="p-4">{device.mac_address}</td>
                <td className="p-4">
                  <span className={`px-2 py-1 rounded-full text-sm ${
                    device.status === 'Online' ? 'bg-green-100 text-green-800' :
                    device.status === 'Blocked' ? 'bg-red-100 text-red-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {device.status}
                  </span>
                </td>
                <td className="p-4">
                  <button
                    className={`text-primary hover:underline mr-4 ${index === 0 ? 'limit-button-example' : ''}`}
                    title="حرك السلايدر عشان تختار أقصى سرعة بالـMbps. اضغط Apply عشان تتطبق."
                  >
                    Limit
                  </button>
                  <button
                    className={`text-danger hover:underline ${index === 0 ? 'block-button-example' : ''}`}
                    title="بـ تمنع الجهاز ده من الوصول للإنترنت فورًا. هتقدر ترجع توصله تاني من هنا."
                  >
                    Block
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default DeviceList;
