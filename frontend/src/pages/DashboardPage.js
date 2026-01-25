import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import { useAuth } from '@/context/AuthContext';
import { useAssistant } from '@/context/AssistantContext';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Avatar, AvatarImage, AvatarFallback } from '@/components/ui/avatar';
import { 
  Send, LogOut, Settings, Bell, 
  MessageCircle, TrendingUp, Sparkles,
  Menu, X, Loader2
} from 'lucide-react';
import { toast } from 'sonner';
import ReactMarkdown from 'react-markdown';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const DashboardPage = () => {
  const { user, logout } = useAuth();
  const { assistants, activeAssistant, selectAssistant } = useAssistant();
  const navigate = useNavigate();
  
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  
  const messagesEndRef = useRef(null);

  // Load chat history when assistant changes
  useEffect(() => {
    if (activeAssistant) {
      loadChatHistory();
    } else {
      setMessages([]);
    }
  }, [activeAssistant]);

  // Load notifications
  useEffect(() => {
    loadNotifications();
  }, []);

  // Auto scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const loadChatHistory = async () => {
    if (!activeAssistant) return;
    
    setLoadingHistory(true);
    try {
      const response = await axios.get(`${API}/chat/history/${activeAssistant.id}`);
      setMessages(response.data);
    } catch (error) {
      console.error('Failed to load history:', error);
    } finally {
      setLoadingHistory(false);
    }
  };

  const loadNotifications = async () => {
    try {
      const response = await axios.get(`${API}/notifications?unread_only=true`);
      setNotifications(response.data);
      setUnreadCount(response.data.length);
    } catch (error) {
      console.error('Failed to load notifications:', error);
    }
  };

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim() || !activeAssistant || loading) return;

    const userMessage = {
      role: 'user',
      content: input,
      assistant: activeAssistant.id,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await axios.post(`${API}/chat`, {
        assistant: activeAssistant.id,
        message: input,
        mode: 'conciso'
      });

      const assistantMessage = {
        role: 'assistant',
        content: response.data.conversational_text,
        metadata: response.data,
        assistant: activeAssistant.id,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Failed to send message:', error);
      toast.error('Erro ao enviar mensagem. Tente novamente.');
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/auth');
  };

  const getAssistantIcon = (id) => {
    switch (id) {
      case 'juliana': return MessageCircle;
      case 'mariana': return Sparkles;
      case 'fred': return TrendingUp;
      default: return MessageCircle;
    }
  };

  return (
    <div className="h-screen flex bg-background overflow-hidden">
      {/* Sidebar */}
      <AnimatePresence>
        {sidebarOpen && (
          <motion.aside
            initial={{ x: -300 }}
            animate={{ x: 0 }}
            exit={{ x: -300 }}
            className="w-80 bg-card border-r border-white/10 flex flex-col"
            data-testid="dashboard-sidebar"
          >
            {/* User Profile */}
            <div className="p-6 border-b border-white/10">
              <div className="flex items-center gap-3 mb-4">
                <Avatar>
                  <AvatarFallback className="bg-gradient-to-br from-juliana to-mariana text-white">
                    {user?.name?.charAt(0).toUpperCase()}
                  </AvatarFallback>
                </Avatar>
                <div className="flex-1">
                  <p className="font-medium">{user?.name}</p>
                  <p className="text-xs text-muted-foreground">{user?.email}</p>
                </div>
              </div>

              <div className="flex gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  className="flex-1"
                  onClick={() => navigate('/preferences')}
                  data-testid="preferences-button"
                >
                  <Settings className="w-4 h-4 mr-2" />
                  Config
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  className="relative"
                  onClick={() => navigate('/notifications')}
                  data-testid="notifications-button"
                >
                  <Bell className="w-4 h-4" />
                  {unreadCount > 0 && (
                    <span className="absolute -top-1 -right-1 w-5 h-5 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
                      {unreadCount}
                    </span>
                  )}
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleLogout}
                  data-testid="logout-button"
                >
                  <LogOut className="w-4 h-4" />
                </Button>
              </div>
            </div>

            {/* Assistants List */}
            <ScrollArea className="flex-1 p-4">
              <h3 className="text-sm font-medium text-muted-foreground mb-3">
                Assistentes
              </h3>
              <div className="space-y-2">
                {Object.values(assistants).map((assistant) => {
                  const Icon = getAssistantIcon(assistant.id);
                  const isActive = activeAssistant?.id === assistant.id;

                  return (
                    <motion.button
                      key={assistant.id}
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      onClick={() => selectAssistant(assistant.id)}
                      className={`w-full p-4 rounded-xl text-left transition-all ${
                        isActive
                          ? `bg-gradient-to-r ${assistant.gradient} text-white shadow-lg`
                          : 'bg-card hover:bg-white/5 border border-white/10'
                      }`}
                      data-testid={`select-assistant-${assistant.id}`}
                    >
                      <div className="flex items-start gap-3">
                        <div className={`p-2 rounded-lg ${isActive ? 'bg-white/20' : 'bg-white/5'}`}>
                          <Icon className="w-5 h-5" />
                        </div>
                        <div className="flex-1">
                          <h4 className="font-medium mb-1">{assistant.name}</h4>
                          <p className={`text-xs ${isActive ? 'text-white/80' : 'text-muted-foreground'}`}>
                            {assistant.role}
                          </p>
                        </div>
                      </div>
                    </motion.button>
                  );
                })}
              </div>
            </ScrollArea>
          </motion.aside>
        )}
      </AnimatePresence>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <header className="h-16 border-b border-white/10 flex items-center justify-between px-6">
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setSidebarOpen(!sidebarOpen)}
              data-testid="toggle-sidebar-button"
            >
              {sidebarOpen ? <X /> : <Menu />}
            </Button>

            {activeAssistant && (
              <div className="flex items-center gap-3">
                <div 
                  className="w-2 h-2 rounded-full animate-pulse"
                  style={{ backgroundColor: activeAssistant.color }}
                />
                <div>
                  <h2 className="font-heading text-lg font-semibold">
                    {activeAssistant.name}
                  </h2>
                  <p className="text-xs text-muted-foreground">
                    {activeAssistant.role}
                  </p>
                </div>
              </div>
            )}
          </div>
        </header>

        {/* Messages Area */}
        <ScrollArea className="flex-1 p-6">
          {!activeAssistant ? (
            <div className="h-full flex items-center justify-center">
              <div className="text-center max-w-md">
                <h3 className="font-heading text-2xl font-semibold mb-2">
                  Selecione um Assistente
                </h3>
                <p className="text-muted-foreground">
                  Escolha Juliana, Mariana ou Fred na barra lateral para começar uma conversa
                </p>
              </div>
            </div>
          ) : loadingHistory ? (
            <div className="h-full flex items-center justify-center">
              <Loader2 className="w-8 h-8 animate-spin text-muted-foreground" />
            </div>
          ) : (
            <div className="max-w-4xl mx-auto space-y-4" data-testid="chat-messages">
              {messages.map((message, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[80%] rounded-2xl p-4 ${
                      message.role === 'user'
                        ? 'bg-muted text-foreground rounded-tr-sm'
                        : `border border-white/20 rounded-tl-sm`
                    }`}
                    style={{
                      backgroundColor: message.role === 'assistant' 
                        ? `${activeAssistant.color}15` 
                        : undefined
                    }}
                    data-testid={`message-${message.role}`}
                  >
                    <div className="prose prose-invert prose-sm max-w-none">
                      <ReactMarkdown>{message.content}</ReactMarkdown>
                    </div>
                  </div>
                </motion.div>
              ))}
              
              {loading && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="flex justify-start"
                >
                  <div 
                    className="p-4 rounded-2xl rounded-tl-sm border border-white/20"
                    style={{ backgroundColor: `${activeAssistant.color}15` }}
                  >
                    <Loader2 className="w-5 h-5 animate-spin" />
                  </div>
                </motion.div>
              )}
              
              <div ref={messagesEndRef} />
            </div>
          )}
        </ScrollArea>

        {/* Input Area */}
        {activeAssistant && (
          <div className="border-t border-white/10 p-4">
            <form onSubmit={sendMessage} className="max-w-4xl mx-auto">
              <div className="flex gap-3">
                <Input
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder={`Converse com ${activeAssistant.name}...`}
                  disabled={loading}
                  className="flex-1 bg-card border-white/10"
                  data-testid="chat-input"
                />
                <Button
                  type="submit"
                  disabled={loading || !input.trim()}
                  className="rounded-full"
                  style={{ backgroundColor: activeAssistant.color }}
                  data-testid="send-message-button"
                >
                  {loading ? (
                    <Loader2 className="w-5 h-5 animate-spin" />
                  ) : (
                    <Send className="w-5 h-5" />
                  )}
                </Button>
              </div>
            </form>
          </div>
        )}
      </div>
    </div>
  );
};

export default DashboardPage;
