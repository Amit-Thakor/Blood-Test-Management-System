'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  BellIcon, 
  CheckIcon,
  TrashIcon,
  CalendarIcon,
  BeakerIcon,
  CreditCardIcon,
  DocumentTextIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';
import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { formatRelativeTime } from '@/lib/utils';

// Mock data for demonstration
const notifications = [
  {
    id: 1,
    title: 'Test Results Available',
    message: 'Your Complete Blood Count (CBC) results are now available for download.',
    type: 'result',
    status: 'unread',
    createdAt: '2024-01-15T10:30:00Z',
    priority: 'high'
  },
  {
    id: 2,
    title: 'Payment Successful',
    message: 'Your payment of ₹1,500 for booking BK001 has been processed successfully.',
    type: 'payment',
    status: 'read',
    createdAt: '2024-01-15T09:15:00Z',
    priority: 'normal'
  },
  {
    id: 3,
    title: 'Appointment Reminder',
    message: 'Your home collection is scheduled for tomorrow at 10:00 AM. Please be available.',
    type: 'appointment',
    status: 'unread',
    createdAt: '2024-01-14T18:00:00Z',
    priority: 'high'
  },
  {
    id: 4,
    title: 'Test Booking Confirmed',
    message: 'Your booking for Diabetes Panel has been confirmed. Booking ID: BK002',
    type: 'booking',
    status: 'read',
    createdAt: '2024-01-14T14:20:00Z',
    priority: 'normal'
  },
  {
    id: 5,
    title: 'Sample Collection Completed',
    message: 'Your blood sample has been collected successfully and sent to the lab for processing.',
    type: 'collection',
    status: 'read',
    createdAt: '2024-01-13T11:45:00Z',
    priority: 'normal'
  },
  {
    id: 6,
    title: 'Payment Reminder',
    message: 'Payment for booking BK003 is pending. Please complete the payment to confirm your appointment.',
    type: 'payment',
    status: 'unread',
    createdAt: '2024-01-12T16:30:00Z',
    priority: 'urgent'
  }
];

const getNotificationIcon = (type: string) => {
  switch (type) {
    case 'result':
      return DocumentTextIcon;
    case 'payment':
      return CreditCardIcon;
    case 'appointment':
    case 'booking':
      return CalendarIcon;
    case 'collection':
      return BeakerIcon;
    default:
      return BellIcon;
  }
};

const getNotificationColor = (type: string, priority: string) => {
  if (priority === 'urgent') return 'text-red-600 bg-red-100';
  if (priority === 'high') return 'text-orange-600 bg-orange-100';
  
  switch (type) {
    case 'result':
      return 'text-green-600 bg-green-100';
    case 'payment':
      return 'text-blue-600 bg-blue-100';
    case 'appointment':
    case 'booking':
      return 'text-purple-600 bg-purple-100';
    case 'collection':
      return 'text-indigo-600 bg-indigo-100';
    default:
      return 'text-gray-600 bg-gray-100';
  }
};

const getPriorityBadge = (priority: string) => {
  switch (priority) {
    case 'urgent':
      return { variant: 'error' as const, label: 'Urgent' };
    case 'high':
      return { variant: 'warning' as const, label: 'High' };
    case 'normal':
      return { variant: 'secondary' as const, label: 'Normal' };
    default:
      return { variant: 'secondary' as const, label: 'Low' };
  }
};

export default function NotificationsPage() {
  const [filter, setFilter] = useState<'all' | 'unread' | 'read'>('all');
  const [selectedNotifications, setSelectedNotifications] = useState<number[]>([]);

  const filteredNotifications = notifications.filter(notification => 
    filter === 'all' || notification.status === filter
  );

  const unreadCount = notifications.filter(n => n.status === 'unread').length;

  const handleMarkAsRead = (id: number) => {
    // Mock mark as read
    console.log(`Marking notification ${id} as read`);
  };

  const handleMarkAllAsRead = () => {
    // Mock mark all as read
    console.log('Marking all notifications as read');
  };

  const handleDelete = (id: number) => {
    // Mock delete
    console.log(`Deleting notification ${id}`);
  };

  const handleBulkAction = (action: 'read' | 'delete') => {
    if (selectedNotifications.length === 0) {
      alert('Please select notifications first');
      return;
    }
    
    console.log(`Bulk ${action} for notifications:`, selectedNotifications);
    setSelectedNotifications([]);
  };

  const toggleSelection = (id: number) => {
    setSelectedNotifications(prev => 
      prev.includes(id) 
        ? prev.filter(nId => nId !== id)
        : [...prev, id]
    );
  };

  const selectAll = () => {
    if (selectedNotifications.length === filteredNotifications.length) {
      setSelectedNotifications([]);
    } else {
      setSelectedNotifications(filteredNotifications.map(n => n.id));
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Notifications</h1>
            <p className="text-gray-600 mt-2">
              Stay updated with your test bookings and results
              {unreadCount > 0 && (
                <span className="ml-2">
                  <Badge variant="error">{unreadCount} unread</Badge>
                </span>
              )}
            </p>
          </div>
          {unreadCount > 0 && (
            <Button onClick={handleMarkAllAsRead} variant="secondary">
              <CheckIcon className="h-4 w-4 mr-2" />
              Mark All Read
            </Button>
          )}
        </div>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>All Notifications</CardTitle>
            <div className="flex items-center space-x-4">
              {/* Filter Buttons */}
              <div className="flex space-x-2">
                {['all', 'unread', 'read'].map((status) => (
                  <Button
                    key={status}
                    variant={filter === status ? 'primary' : 'ghost'}
                    size="sm"
                    onClick={() => setFilter(status as any)}
                  >
                    {status.charAt(0).toUpperCase() + status.slice(1)}
                    {status === 'unread' && unreadCount > 0 && (
                      <Badge variant="error" className="ml-2">{unreadCount}</Badge>
                    )}
                  </Button>
                ))}
              </div>

              {/* Bulk Actions */}
              {selectedNotifications.length > 0 && (
                <div className="flex space-x-2">
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={() => handleBulkAction('read')}
                  >
                    <CheckIcon className="h-4 w-4 mr-1" />
                    Mark Read
                  </Button>
                  <Button
                    variant="error"
                    size="sm"
                    onClick={() => handleBulkAction('delete')}
                  >
                    <TrashIcon className="h-4 w-4 mr-1" />
                    Delete
                  </Button>
                </div>
              )}
            </div>
          </div>
        </CardHeader>
        <CardBody>
          {/* Select All */}
          {filteredNotifications.length > 0 && (
            <div className="flex items-center justify-between mb-4 pb-4 border-b">
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={selectedNotifications.length === filteredNotifications.length}
                  onChange={selectAll}
                  className="h-4 w-4 text-primary-600 rounded border-gray-300"
                />
                <span className="ml-2 text-sm text-gray-600">
                  Select all ({filteredNotifications.length})
                </span>
              </label>
              <span className="text-sm text-gray-500">
                {selectedNotifications.length} selected
              </span>
            </div>
          )}

          {/* Notifications List */}
          <div className="space-y-4">
            {filteredNotifications.length === 0 ? (
              <div className="text-center py-12">
                <BellIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500">No notifications found</p>
              </div>
            ) : (
              filteredNotifications.map((notification, index) => {
                const NotificationIcon = getNotificationIcon(notification.type);
                const colorClasses = getNotificationColor(notification.type, notification.priority);
                const priorityBadge = getPriorityBadge(notification.priority);
                const isSelected = selectedNotifications.includes(notification.id);

                return (
                  <motion.div
                    key={notification.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3, delay: index * 0.05 }}
                    className={`p-4 border rounded-lg transition-all ${
                      notification.status === 'unread' 
                        ? 'border-primary-200 bg-primary-50' 
                        : 'border-gray-200 hover:border-gray-300'
                    } ${isSelected ? 'ring-2 ring-primary-500' : ''}`}
                  >
                    <div className="flex items-start space-x-4">
                      {/* Selection Checkbox */}
                      <input
                        type="checkbox"
                        checked={isSelected}
                        onChange={() => toggleSelection(notification.id)}
                        className="h-4 w-4 text-primary-600 rounded border-gray-300 mt-1"
                      />

                      {/* Notification Icon */}
                      <div className={`p-2 rounded-full ${colorClasses}`}>
                        <NotificationIcon className="h-5 w-5" />
                      </div>

                      {/* Notification Content */}
                      <div className="flex-1 min-w-0">
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <div className="flex items-center space-x-2 mb-1">
                              <h3 className={`font-semibold ${
                                notification.status === 'unread' ? 'text-gray-900' : 'text-gray-700'
                              }`}>
                                {notification.title}
                              </h3>
                              {notification.status === 'unread' && (
                                <div className="w-2 h-2 bg-primary-600 rounded-full"></div>
                              )}
                              <Badge variant={priorityBadge.variant} size="sm">
                                {priorityBadge.label}
                              </Badge>
                            </div>
                            <p className="text-sm text-gray-600 mb-2">
                              {notification.message}
                            </p>
                            <div className="flex items-center text-xs text-gray-500">
                              <CalendarIcon className="h-3 w-3 mr-1" />
                              {formatRelativeTime(notification.createdAt)}
                            </div>
                          </div>

                          {/* Action Buttons */}
                          <div className="flex space-x-2 ml-4">
                            {notification.status === 'unread' && (
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleMarkAsRead(notification.id)}
                              >
                                <CheckIcon className="h-4 w-4" />
                              </Button>
                            )}
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleDelete(notification.id)}
                            >
                              <TrashIcon className="h-4 w-4" />
                            </Button>
                          </div>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                );
              })
            )}
          </div>
        </CardBody>
      </Card>
    </div>
  );
}
