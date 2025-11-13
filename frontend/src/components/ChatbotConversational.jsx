import { useState, useEffect, useRef } from 'react';
import { createComment, getProducts } from '../services/api';
import { MessageCircle, Send, Sparkles, Brain, Zap } from 'lucide-react';
import toast from 'react-hot-toast';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const ChatbotConversational = () => {
  const [products, setProducts] = useState({});
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [userName, setUserName] = useState('');
  const [selectedLine, setSelectedLine] = useState('');
  const [selectedProduct, setSelectedProduct] = useState('');
  const [selectedAge, setSelectedAge] = useState('');
  const [conversationState, setConversationState] = useState('greeting'); // greeting, name, line, product, age, comment, finished
  const messagesEndRef = useRef(null);
  const hasInitialized = useRef(false);

  useEffect(() => {
    if (!hasInitialized.current) {
      loadProducts();
      addBotMessage('[HI] Bienvenido a SaborChat con PLN Avanzado. Escribe "Hola" o saludame para empezar');
      hasInitialized.current = true;
    }
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadProducts = async () => {
    try {
      const data = await getProducts();
      setProducts(data);
    } catch (error) {
      toast.error('Error al cargar productos');
    }
  };

  const addBotMessage = (content, nlpData = null) => {
    setMessages(prev => [...prev, {
      sender: 'bot',
      content,
      nlpData,
      timestamp: new Date()
    }]);
  };

  const addUserMessage = (content) => {
    setMessages(prev => [...prev, {
      sender: 'user',
      content,
      timestamp: new Date()
    }]);
  };

  const analyzeMessage = async (message) => {
    try {
      const response = await axios.post(`${API_URL}/api/conversation/analyze`, {
        message: message,
        context: {
          user_name: userName,
          selected_line: selectedLine,
          selected_product: selectedProduct,
          selected_age: selectedAge,
          conversation_state: conversationState
        }
      });

      return response.data;
    } catch (error) {
      console.error('Error al analizar mensaje:', error);
      return null;
    }
  };

  const handleSendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');
    setIsLoading(true);

    // Mostrar mensaje del usuario
    addUserMessage(userMessage);

    // Analizar mensaje con NLP
    const analysis = await analyzeMessage(userMessage);

    if (!analysis) {
      addBotMessage('Lo siento, hubo un error al procesar tu mensaje. ¿Podrías intentarlo de nuevo?');
      setIsLoading(false);
      return;
    }

    // Procesar según el estado de la conversación
    await processConversation(userMessage, analysis);
    setIsLoading(false);
  };

  const processConversation = async (userMessage, analysis) => {
    const { nlp_analysis, bot_response, tokenization, embedding } = analysis;
    const { intent, entities } = nlp_analysis;

    // Agregar respuesta del bot con datos de NLP
    addBotMessage(bot_response, {
      intent,
      entities,
      tokens: tokenization.num_tokens,
      embedding_dim: embedding.dimension
    });

    // Actualizar estado según las entidades detectadas
    if (entities.name && !userName) {
      setUserName(entities.name);
      setConversationState('line');
    }

    if (entities.product_line) {
      setSelectedLine(entities.product_line.line);
      setConversationState('product');
    }

    if (entities.product) {
      setSelectedProduct(entities.product.product);
      if (!selectedLine) {
        setSelectedLine(entities.product.line);
      }
      setConversationState('age');
    }

    if (entities.age) {
      setSelectedAge(entities.age.group);
      setConversationState('comment');
    }

    // Si estamos en estado de comentario final, guardarlo
    if (conversationState === 'comment' && !entities.age && !entities.product && !entities.product_line) {
      await saveComment(userMessage);
    }
  };

  const saveComment = async (comentario) => {
    if (!selectedLine || !selectedProduct || !selectedAge) {
      addBotMessage('Parece que falta información. ¿Podrías decirme qué línea de productos visitaste, qué producto probaste y tu edad?');
      return;
    }

    setIsLoading(true);

    try {
      const response = await createComment({
        linea: selectedLine,
        producto: selectedProduct,
        edad: selectedAge,
        comentario: comentario,
      });

      const sentimentEmoji = {
        positivo: '😊',
        negativo: '😔',
        neutral: '😐',
      };

      const analysisMessage = `
🎯 ¡Análisis completado con éxito!

${sentimentEmoji[response.sentimiento]} **Sentimiento detectado:** ${response.sentimiento.toUpperCase()}
📊 **Confianza:** ${(response.score * 100).toFixed(1)}%

🔤 **Tokenización:** ${response.num_tokens || 0} tokens procesados
🧠 **Embedding:** Vectores de ${response.embedding_dim || 768} dimensiones

${response.keywords_sentiment?.positivas?.length > 0 ?
          `✅ **Palabras positivas:** ${response.keywords_sentiment.positivas.join(', ')}` : ''}
${response.keywords_sentiment?.negativas?.length > 0 ?
          `⚠️ **Palabras negativas:** ${response.keywords_sentiment.negativas.join(', ')}` : ''}

¡Tu feedback es muy valioso para nosotros! Gracias por compartirlo, ${userName || 'amigo/a'}.
      `.trim();

      addBotMessage(analysisMessage);

      setTimeout(() => {
        addBotMessage('¿Te gustaría dejar otro comentario? Escribe "sí" o "no"');
        setConversationState('restart');
      }, 1500);

      toast.success('¡Comentario guardado exitosamente!');
    } catch (error) {
      toast.error('Error al guardar comentario');
      addBotMessage('Lo siento, hubo un error al guardar tu comentario. ¿Podrías intentarlo de nuevo?');
    } finally {
      setIsLoading(false);
    }
  };

  const resetConversation = () => {
    setUserName('');
    setSelectedLine('');
    setSelectedProduct('');
    setSelectedAge('');
    setConversationState('greeting');
    addBotMessage('¡Perfecto! Empecemos de nuevo. Salúdame para comenzar 👋');
  };

  const renderNLPBadge = (nlpData) => {
    if (!nlpData) return null;

    return (
      <div className="mt-2 flex flex-wrap gap-2 text-xs">
        <span className="bg-purple-100 text-purple-700 px-2 py-1 rounded-full flex items-center gap-1">
          <Brain className="w-3 h-3" />
          Intención: {nlpData.intent}
        </span>
        <span className="bg-blue-100 text-blue-700 px-2 py-1 rounded-full flex items-center gap-1">
          <Zap className="w-3 h-3" />
          {nlpData.tokens} tokens
        </span>
        <span className="bg-green-100 text-green-700 px-2 py-1 rounded-full">
          Embedding: {nlpData.embedding_dim}D
        </span>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-blue-50 to-cyan-50 py-8 px-4">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-purple-500 to-blue-500 rounded-full mb-4 shadow-lg">
            <MessageCircle className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            SaborChat
            <span className="ml-2 text-2xl bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent">
              NLP Avanzado
            </span>
          </h1>
          <p className="text-gray-600">
            Conversación natural con análisis de PLN en tiempo real
          </p>
          <div className="mt-3 flex justify-center gap-3 text-sm">
            <span className="bg-purple-100 text-purple-700 px-3 py-1 rounded-full">
              🧠 Embeddings
            </span>
            <span className="bg-blue-100 text-blue-700 px-3 py-1 rounded-full">
              🔍 Similitud Semántica
            </span>
            <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full">
              📝 Tokenización
            </span>
          </div>
        </div>

        {/* Chat Container */}
        <div className="bg-white rounded-2xl shadow-2xl overflow-hidden">
          {/* Messages */}
          <div className="h-[500px] overflow-y-auto p-6 space-y-4 bg-gradient-to-b from-gray-50 to-white">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[80%] ${
                    message.sender === 'user'
                      ? 'bg-gradient-to-br from-purple-500 to-blue-500 text-white rounded-2xl rounded-tr-sm'
                      : 'bg-white border-2 border-gray-200 text-gray-800 rounded-2xl rounded-tl-sm'
                  } px-4 py-3 shadow-md`}
                >
                  <p className="whitespace-pre-line">{message.content}</p>
                  {message.sender === 'bot' && renderNLPBadge(message.nlpData)}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <div className="bg-white border-2 border-gray-200 px-4 py-3 rounded-2xl rounded-tl-sm shadow-md">
                  <div className="flex items-center space-x-2">
                    <div className="spinner"></div>
                    <span className="text-gray-600">Analizando con PLN...</span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="border-t-2 border-gray-200 p-4 bg-gray-50">
            <div className="flex space-x-2">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                placeholder="Escribe tu mensaje aquí..."
                className="flex-1 px-4 py-3 border-2 border-purple-300 rounded-lg focus:outline-none focus:border-purple-500 focus:ring-2 focus:ring-purple-200"
                disabled={isLoading}
              />
              <button
                onClick={handleSendMessage}
                disabled={isLoading || !input.trim()}
                className="bg-gradient-to-r from-purple-500 to-blue-500 hover:from-purple-600 hover:to-blue-600 text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
              >
                <Send className="w-5 h-5" />
                <span>Enviar</span>
              </button>
            </div>

            {/* Context Display */}
            {(userName || selectedLine || selectedProduct || selectedAge) && (
              <div className="mt-3 p-3 bg-purple-50 rounded-lg border border-purple-200">
                <div className="text-xs text-gray-600 font-semibold mb-1">Contexto de la conversación:</div>
                <div className="flex flex-wrap gap-2 text-xs">
                  {userName && (
                    <span className="bg-white px-2 py-1 rounded border border-purple-200">
                      👤 {userName}
                    </span>
                  )}
                  {selectedLine && (
                    <span className="bg-white px-2 py-1 rounded border border-purple-200">
                      📦 {selectedLine}
                    </span>
                  )}
                  {selectedProduct && (
                    <span className="bg-white px-2 py-1 rounded border border-purple-200">
                      🍽️ {selectedProduct}
                    </span>
                  )}
                  {selectedAge && (
                    <span className="bg-white px-2 py-1 rounded border border-purple-200">
                      🎂 {selectedAge}
                    </span>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-6 text-sm text-gray-500 space-y-2">
          <p>
            ¿Eres administrador?{' '}
            <a href="/dashboard" className="text-purple-600 hover:underline font-semibold">
              Ir al Dashboard
            </a>
          </p>
          <p className="text-xs text-gray-400">
            Técnicas de PLN: Tokenización • Embeddings • Similitud Semántica • Extracción de Entidades • Análisis de Sentimiento
          </p>
        </div>
      </div>
    </div>
  );
};

export default ChatbotConversational;
