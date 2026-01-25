import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Badge } from '@/components/ui/badge';
import { ArrowLeft, Check, X, Trash2 } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const NotificationsPage = () => {
  const navigate = useNavigate();
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadNotifications();
  }, []);

  const loadNotifications = async () => {
    try {
      const response = await axios.get(`${API}/notifications`);
      setNotifications(response.data);
    } catch (error) {
      console.error('Failed to load notifications:', error);
      toast.error('Erro ao carregar notificações');
    } finally {
      setLoading(false);
    }
  };

  const markAsRead = async (notificationId) => {
    try {
      await axios.patch(`${API}/notifications/${notificationId}/read`);
      setNotifications(prev =>
        prev.map(n => n.id === notificationId ? { ...n, read: true } : n)
      );
      toast.success('Marcada como lida');
    } catch (error) {
      toast.error('Erro ao marcar como lida');
    }
  };

  const deleteNotification = async (notificationId) => {
    try {
      await axios.delete(`${API}/notifications/${notificationId}`);
      setNotifications(prev => prev.filter(n => n.id !== notificationId));
      toast.success('Notificação removida');
    } catch (error) {
      toast.error('Erro ao remover notificação');
    }
  };

  const getAssistantColor = (assistant) => {
    const colors = {
      juliana: '#FB7185',
      mariana: '#8B5CF6',
      fred: '#10B981'
    };
    return colors[assistant] || '#64748B';
  };

  const getTypeLabel = (type) => {
    const labels = {
      stock_alert: 'Alerta de Ação',
      fashion_trend: 'Tendência de Moda',
      general: 'Geral'
    };
    return labels[type] || 'Notificação';
  };

  return (
    <div className="min-h-screen bg-background p-6">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              onClick={() => navigate('/dashboard')}
              data-testid="back-button"
            >
              <ArrowLeft className="w-5 h-5 mr-2" />
              Voltar
            </Button>
            <h1 className="font-heading text-4xl font-bold">Notificações</h1>
          </div>

          {notifications.length > 0 && (
            <Badge variant="secondary" data-testid="notifications-count">
              {notifications.filter(n => !n.read).length} não lidas
            </Badge>
          )}
        </div>

        <ScrollArea className="h-[calc(100vh-200px)]">
          {loading ? (
            <div className="text-center py-12 text-muted-foreground">
              Carregando...
            </div>
          ) : notifications.length === 0 ? (
            <Card className="p-12 text-center backdrop-blur-xl bg-card/50 border-white/10">
              <p className="text-muted-foreground">
                Você não tem notificações no momento
              </p>
            </Card>
          ) : (
            <div className="space-y-3">
              {notifications.map((notification, index) => (
                <motion.div
                  key={notification.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.05 }}
                >
                  <Card
                    className={`p-4 backdrop-blur-xl bg-card/50 border-white/10 ${
                      !notification.read ? 'border-l-4' : ''
                    }`}
                    style={{
                      borderLeftColor: !notification.read
                        ? getAssistantColor(notification.assistant)
                        : undefined
                    }}
                    data-testid="notification-card"
                  >
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <Badge
                            variant="outline"
                            style={{
                              borderColor: getAssistantColor(notification.assistant),
                              color: getAssistantColor(notification.assistant)
                            }}
                          >
                            {notification.assistant.charAt(0).toUpperCase() + 
                             notification.assistant.slice(1)}
                          </Badge>
                          <Badge variant="secondary">
                            {getTypeLabel(notification.type)}
                          </Badge>
                          {!notification.read && (
                            <Badge className="bg-blue-500/20 text-blue-400 border-blue-500/30">
                              Nova
                            </Badge>
                          )}
                        </div>

                        <p className="text-sm mb-2">{notification.message}</p>

                        <p className="text-xs text-muted-foreground">
                          {new Date(notification.created_at).toLocaleString('pt-BR')}
                        </p>
                      </div>

                      <div className="flex gap-2">
                        {!notification.read && (
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => markAsRead(notification.id)}
                            data-testid="mark-read-button"
                          >
                            <Check className="w-4 h-4" />
                          </Button>
                        )}
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => deleteNotification(notification.id)}
                          data-testid="delete-notification-button"
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  </Card>
                </motion.div>
              ))}
            </div>
          )}
        </ScrollArea>
      </div>
    </div>
  );
};

export default NotificationsPage;
