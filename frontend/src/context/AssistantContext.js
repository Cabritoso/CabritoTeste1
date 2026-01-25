import React, { createContext, useContext, useState } from 'react';

const ASSISTANTS = {
  juliana: {
    id: 'juliana',
    name: 'Juliana',
    role: 'A Amiga',
    description: 'Conselheira empática, honesta e direta',
    color: '#FB7185',
    gradient: 'from-rose-500 to-orange-400',
    avatar: 'https://images.unsplash.com/photo-1718965018802-897e94ce7f15?crop=entropy&cs=srgb&fm=jpg&q=85'
  },
  mariana: {
    id: 'mariana',
    name: 'Mariana',
    role: 'Especialista em Moda',
    description: 'Estilista de moda masculina',
    color: '#8B5CF6',
    gradient: 'from-violet-600 to-indigo-400',
    avatar: 'https://images.unsplash.com/photo-1758900727792-e411697fc0a7?crop=entropy&cs=srgb&fm=jpg&q=85'
  },
  fred: {
    id: 'fred',
    name: 'Fred',
    role: 'Analista de Investimentos',
    description: 'Especialista em mercado financeiro',
    color: '#10B981',
    gradient: 'from-emerald-500 to-teal-400',
    avatar: 'https://images.unsplash.com/photo-1765776830139-72b2184dae5a?crop=entropy&cs=srgb&fm=jpg&q=85'
  }
};

const AssistantContext = createContext(null);

export const useAssistant = () => {
  const context = useContext(AssistantContext);
  if (!context) {
    throw new Error('useAssistant must be used within AssistantProvider');
  }
  return context;
};

export const AssistantProvider = ({ children }) => {
  const [activeAssistant, setActiveAssistant] = useState(null);

  const selectAssistant = (assistantId) => {
    setActiveAssistant(ASSISTANTS[assistantId]);
  };

  const clearAssistant = () => {
    setActiveAssistant(null);
  };

  const value = {
    assistants: ASSISTANTS,
    activeAssistant,
    selectAssistant,
    clearAssistant
  };

  return (
    <AssistantContext.Provider value={value}>
      {children}
    </AssistantContext.Provider>
  );
};

export { ASSISTANTS };
