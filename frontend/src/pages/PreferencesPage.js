import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '@/context/AuthContext';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { ArrowLeft } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const PreferencesPage = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [preferences, setPreferences] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadPreferences();
  }, []);

  const loadPreferences = async () => {
    try {
      const response = await axios.get(`${API}/preferences`);
      setPreferences(response.data);
    } catch (error) {
      console.error('Failed to load preferences:', error);
    }
  };

  const updatePreference = async (assistant, key, value) => {
    setLoading(true);
    try {
      const response = await axios.put(`${API}/preferences`, {
        assistant,
        key,
        value
      });
      setPreferences(response.data);
      toast.success('Preferência atualizada!');
    } catch (error) {
      toast.error('Erro ao atualizar preferência');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background p-6">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center gap-4 mb-8">
          <Button
            variant="ghost"
            onClick={() => navigate('/dashboard')}
            data-testid="back-to-dashboard-button"
          >
            <ArrowLeft className="w-5 h-5 mr-2" />
            Voltar
          </Button>
          <h1 className="font-heading text-4xl font-bold">Preferências</h1>
        </div>

        <Tabs defaultValue="juliana" className="w-full">
          <TabsList className="grid w-full grid-cols-3 mb-8">
            <TabsTrigger value="juliana" data-testid="juliana-tab">
              Juliana
            </TabsTrigger>
            <TabsTrigger value="mariana" data-testid="mariana-tab">
              Mariana
            </TabsTrigger>
            <TabsTrigger value="fred" data-testid="fred-tab">
              Fred
            </TabsTrigger>
          </TabsList>

          {/* Juliana Preferences */}
          <TabsContent value="juliana">
            <Card className="p-6 space-y-6 backdrop-blur-xl bg-card/50 border-white/10">
              <div>
                <h3 className="text-xl font-semibold mb-4 text-juliana">
                  Configurações da Juliana
                </h3>
                <p className="text-sm text-muted-foreground mb-6">
                  Personalize como Juliana interage com você
                </p>
              </div>

              <div className="space-y-4">
                <div>
                  <Label>Modo de Resposta Padrão</Label>
                  <Select
                    value={preferences?.juliana?.response_mode || 'conciso'}
                    onValueChange={(value) => updatePreference('juliana', 'response_mode', value)}
                  >
                    <SelectTrigger data-testid="juliana-response-mode">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="conciso">Conciso</SelectItem>
                      <SelectItem value="detalhado">Detalhado</SelectItem>
                      <SelectItem value="passo-a-passo">Passo a Passo</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label>Tom de Conversa</Label>
                  <Select
                    value={preferences?.juliana?.tone || 'equilibrado'}
                    onValueChange={(value) => updatePreference('juliana', 'tone', value)}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="casual">Casual e descontraído</SelectItem>
                      <SelectItem value="equilibrado">Equilibrado</SelectItem>
                      <SelectItem value="formal">Mais formal</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
            </Card>
          </TabsContent>

          {/* Mariana Preferences */}
          <TabsContent value="mariana">
            <Card className="p-6 space-y-6 backdrop-blur-xl bg-card/50 border-white/10">
              <div>
                <h3 className="text-xl font-semibold mb-4 text-mariana">
                  Configurações da Mariana
                </h3>
                <p className="text-sm text-muted-foreground mb-6">
                  Ajuste suas preferências de estilo e moda
                </p>
              </div>

              <div className="space-y-4">
                <div>
                  <Label>Estilo Pessoal</Label>
                  <Select
                    value={preferences?.mariana?.style || 'casual'}
                    onValueChange={(value) => updatePreference('mariana', 'style', value)}
                  >
                    <SelectTrigger data-testid="mariana-style">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="casual">Casual Urbano</SelectItem>
                      <SelectItem value="formal">Formal/Alfaiataria</SelectItem>
                      <SelectItem value="streetwear">Streetwear</SelectItem>
                      <SelectItem value="minimalista">Minimalista</SelectItem>
                      <SelectItem value="preppy">Preppy</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label>Tipo de Corpo</Label>
                  <Select
                    value={preferences?.mariana?.body_type || 'medio'}
                    onValueChange={(value) => updatePreference('mariana', 'body_type', value)}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="magro">Magro</SelectItem>
                      <SelectItem value="atletico">Atlético</SelectItem>
                      <SelectItem value="medio">Médio</SelectItem>
                      <SelectItem value="robusto">Robusto</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label>Orçamento Preferencial</Label>
                  <Select
                    value={preferences?.mariana?.budget || 'intermediaria'}
                    onValueChange={(value) => updatePreference('mariana', 'budget', value)}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="economica">Econômica</SelectItem>
                      <SelectItem value="intermediaria">Intermediária</SelectItem>
                      <SelectItem value="premium">Premium</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label>Altura (cm)</Label>
                  <Input
                    type="number"
                    placeholder="175"
                    value={preferences?.mariana?.height || ''}
                    onChange={(e) => updatePreference('mariana', 'height', e.target.value)}
                    data-testid="mariana-height"
                  />
                </div>
              </div>
            </Card>
          </TabsContent>

          {/* Fred Preferences */}
          <TabsContent value="fred">
            <Card className="p-6 space-y-6 backdrop-blur-xl bg-card/50 border-white/10">
              <div>
                <h3 className="text-xl font-semibold mb-4 text-fred">
                  Configurações do Fred
                </h3>
                <p className="text-sm text-muted-foreground mb-6">
                  Configure seu perfil de investidor
                </p>
              </div>

              <div className="space-y-4">
                <div>
                  <Label>Perfil de Risco</Label>
                  <Select
                    value={preferences?.fred?.risk_profile || 'moderado'}
                    onValueChange={(value) => updatePreference('fred', 'risk_profile', value)}
                  >
                    <SelectTrigger data-testid="fred-risk-profile">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="conservador">Conservador</SelectItem>
                      <SelectItem value="moderado">Moderado</SelectItem>
                      <SelectItem value="agressivo">Agressivo</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label>Horizonte de Investimento</Label>
                  <Select
                    value={preferences?.fred?.investment_horizon || 'medio'}
                    onValueChange={(value) => updatePreference('fred', 'investment_horizon', value)}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="curto">Curto Prazo (dias/semanas)</SelectItem>
                      <SelectItem value="medio">Médio Prazo (meses)</SelectItem>
                      <SelectItem value="longo">Longo Prazo (anos)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label>Mercado de Interesse</Label>
                  <Select
                    value={preferences?.fred?.market_interest || 'ambos'}
                    onValueChange={(value) => updatePreference('fred', 'market_interest', value)}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="brasileiro">Brasileiro</SelectItem>
                      <SelectItem value="internacional">Internacional</SelectItem>
                      <SelectItem value="ambos">Ambos</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label>Alertas de Preço</Label>
                  <Select
                    value={preferences?.fred?.price_alerts || 'diario'}
                    onValueChange={(value) => updatePreference('fred', 'price_alerts', value)}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="tempo_real">Tempo Real</SelectItem>
                      <SelectItem value="diario">Diário</SelectItem>
                      <SelectItem value="semanal">Semanal</SelectItem>
                      <SelectItem value="desativado">Desativado</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default PreferencesPage;
