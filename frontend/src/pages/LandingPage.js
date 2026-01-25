import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAssistant } from '@/context/AssistantContext';
import { MessageCircle, TrendingUp, Sparkles } from 'lucide-react';

const LandingPage = () => {
  const navigate = useNavigate();
  const { assistants, selectAssistant } = useAssistant();

  const handleSelectAssistant = (assistantId) => {
    selectAssistant(assistantId);
    navigate('/dashboard');
  };

  const getIcon = (id) => {
    switch (id) {
      case 'juliana':
        return MessageCircle;
      case 'mariana':
        return Sparkles;
      case 'fred':
        return TrendingUp;
      default:
        return MessageCircle;
    }
  };

  return (
    <div className="min-h-screen bg-background overflow-hidden">
      {/* Header */}
      <div className="absolute top-0 left-0 right-0 p-6 z-10">
        <div className="flex justify-between items-center max-w-7xl mx-auto">
          <h1 className="font-heading text-3xl font-bold bg-gradient-to-r from-juliana via-mariana to-fred bg-clip-text text-transparent">
            TriadAI
          </h1>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => navigate('/auth')}
            className="px-6 py-2 rounded-full bg-white/10 backdrop-blur-sm border border-white/20 hover:bg-white/20 transition-colors"
            data-testid="landing-login-button"
          >
            Entrar
          </motion.button>
        </div>
      </div>

      {/* Hero Section */}
      <div className="h-screen grid md:grid-cols-3 gap-4 p-4">
        {Object.values(assistants).map((assistant, index) => {
          const Icon = getIcon(assistant.id);
          
          return (
            <motion.div
              key={assistant.id}
              initial={{ opacity: 0, y: 50 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.2 }}
              whileHover={{ scale: 1.02 }}
              onClick={() => handleSelectAssistant(assistant.id)}
              className="group relative cursor-pointer rounded-3xl overflow-hidden"
              data-testid={`assistant-card-${assistant.id}`}
            >
              {/* Background Image */}
              <div 
                className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-110"
                style={{ backgroundImage: `url(${assistant.avatar})` }}
              />
              
              {/* Overlay */}
              <div className={`absolute inset-0 bg-gradient-to-t ${assistant.gradient} opacity-60 group-hover:opacity-80 transition-opacity duration-300`} />
              
              {/* Content */}
              <div className="relative h-full flex flex-col justify-end p-8 text-white">
                <div className="mb-6">
                  <Icon className="w-12 h-12 mb-4" />
                </div>
                
                <motion.div
                  initial={{ y: 20, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  transition={{ delay: index * 0.2 + 0.3 }}
                >
                  <h2 className="font-heading text-4xl md:text-5xl font-bold mb-2">
                    {assistant.name}
                  </h2>
                  <p className="text-xl mb-2 opacity-90">{assistant.role}</p>
                  <p className="text-sm opacity-75">{assistant.description}</p>
                  
                  <motion.div
                    className="mt-6 opacity-0 group-hover:opacity-100 transition-opacity duration-300"
                  >
                    <div className="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-white/20 backdrop-blur-sm border border-white/30">
                      <span>Conversar agora</span>
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                      </svg>
                    </div>
                  </motion.div>
                </motion.div>
              </div>
            </motion.div>
          );
        })}
      </div>

      {/* Footer Info */}
      <div className="absolute bottom-0 left-0 right-0 p-6 text-center text-sm text-muted-foreground">
        <p>Três assistentes especializados em uma única plataforma</p>
      </div>
    </div>
  );
};

export default LandingPage;
