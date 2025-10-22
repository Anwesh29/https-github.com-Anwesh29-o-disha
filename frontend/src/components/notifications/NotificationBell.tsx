'use client';

import { useState, useEffect } from 'react';
import { Bell, X, CheckCircle, AlertCircle, InfoIcon } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover';
import { useSocket } from '@/hooks/use-socket';
import { formatDistanceToNow } from 'date-fns';

interface Notification {
  id: string;
  type: 'status_update' | 'new_application' | 'match_update';
  title: string;
  message: string;
  timestamp: Date;
  read: boolean;
  data?: any;
}

export function NotificationBell() {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [isOpen, setIsOpen] = useState(false);

  // Listen for application status change events (for students)
  useSocket('application_status_changed', (data) => {
    const notification: Notification = {
      id: Date.now().toString(),
      type: 'status_update',
      title: 'Application Status Updated',
      message: data.message || `Your application for ${data.job_title} is now ${data.new_status}`,
      timestamp: new Date(),
      read: false,
      data
    };
    addNotification(notification);
  });

  // Listen for new application events (for employers)
  useSocket('new_application_received', (data) => {
    const notification: Notification = {
      id: Date.now().toString(),
      type: 'new_application',
      title: 'New Application',
      message: data.message || `${data.student_name} applied to ${data.job_title}`,
      timestamp: new Date(),
      read: false,
      data
    };
    addNotification(notification);
  });

  // Listen for match score update events
  useSocket('match_score_updated', (data) => {
    const notification: Notification = {
      id: Date.now().toString(),
      type: 'match_update',
      title: 'Match Score Updated',
      message: data.message || `Your match score for a job has been updated`,
      timestamp: new Date(),
      read: false,
      data
    };
    addNotification(notification);
  });

  // Add notification to list
  const addNotification = (notification: Notification) => {
    setNotifications(prev => [notification, ...prev].slice(0, 20)); // Keep last 20 notifications
    setUnreadCount(prev => prev + 1);

    // Auto-dismiss animation for bell icon
    const bellIcon = document.getElementById('notification-bell');
    if (bellIcon) {
      bellIcon.classList.add('animate-bounce');
      setTimeout(() => {
        bellIcon.classList.remove('animate-bounce');
      }, 1000);
    }
  };

  // Mark notification as read
  const markAsRead = (notificationId: string) => {
    setNotifications(prev =>
      prev.map(notif =>
        notif.id === notificationId ? { ...notif, read: true } : notif
      )
    );
    setUnreadCount(prev => Math.max(0, prev - 1));
  };

  // Mark all as read
  const markAllAsRead = () => {
    setNotifications(prev =>
      prev.map(notif => ({ ...notif, read: true }))
    );
    setUnreadCount(0);
  };

  // Clear all notifications
  const clearAll = () => {
    setNotifications([]);
    setUnreadCount(0);
  };

  // Get icon for notification type
  const getNotificationIcon = (type: string) => {
    switch (type) {
      case 'status_update':
        return <CheckCircle className="h-5 w-5 text-green-500" />;
      case 'new_application':
        return <InfoIcon className="h-5 w-5 text-blue-500" />;
      case 'match_update':
        return <AlertCircle className="h-5 w-5 text-yellow-500" />;
      default:
        return <Bell className="h-5 w-5 text-gray-500" />;
    }
  };

  return (
    <Popover open={isOpen} onOpenChange={setIsOpen}>
      <PopoverTrigger asChild>
        <Button
          variant="ghost"
          size="icon"
          className="relative"
          id="notification-bell"
        >
          <Bell className="h-5 w-5" />
          {unreadCount > 0 && (
            <Badge
              variant="destructive"
              className="absolute -top-1 -right-1 h-5 w-5 flex items-center justify-center p-0 text-xs"
            >
              {unreadCount > 9 ? '9+' : unreadCount}
            </Badge>
          )}
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-80 p-0" align="end">
        <div className="flex items-center justify-between border-b p-4">
          <h3 className="font-semibold">Notifications</h3>
          {notifications.length > 0 && (
            <Button
              variant="ghost"
              size="sm"
              onClick={markAllAsRead}
              className="text-xs"
            >
              Mark all read
            </Button>
          )}
        </div>
        <div className="max-h-[400px] overflow-y-auto">
          {notifications.length === 0 ? (
            <div className="p-8 text-center text-muted-foreground">
              <Bell className="h-12 w-12 mx-auto mb-2 opacity-50" />
              <p>No new notifications</p>
            </div>
          ) : (
            <div className="divide-y">
              {notifications.map((notif) => (
                <div
                  key={notif.id}
                  className={`p-4 hover:bg-muted/50 cursor-pointer transition-colors ${
                    !notif.read ? 'bg-muted/30' : ''
                  }`}
                  onClick={() => markAsRead(notif.id)}
                >
                  <div className="flex gap-3">
                    <div className="flex-shrink-0 mt-1">
                      {getNotificationIcon(notif.type)}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-start justify-between gap-2">
                        <p className="font-medium text-sm">{notif.title}</p>
                        {!notif.read && (
                          <div className="h-2 w-2 rounded-full bg-blue-500 flex-shrink-0 mt-1" />
                        )}
                      </div>
                      <p className="text-sm text-muted-foreground mt-1">
                        {notif.message}
                      </p>
                      <p className="text-xs text-muted-foreground mt-2">
                        {formatDistanceToNow(notif.timestamp, { addSuffix: true })}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
        {notifications.length > 0 && (
          <div className="border-t p-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={clearAll}
              className="w-full text-xs"
            >
              <X className="h-4 w-4 mr-2" />
              Clear All
            </Button>
          </div>
        )}
      </PopoverContent>
    </Popover>
  );
}

