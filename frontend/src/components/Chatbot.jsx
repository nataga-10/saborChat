import { useState, useEffect, useRef } from 'react';
import { createComment, getProducts } from '../services/api';
import { MessageCircle, Send, Sparkles } from 'lucide-react';
import toast from 'react-hot-toast';

const Chatbot = () => {
  const [products, setProducts] = useState({});
  const [messages, setMessages] = useState([]);
  const [currentStep, setCurrentStep] = useState('welcome');
  const [selectedLine, setSelectedLine] = useState('');
  const [selectedProduct, setSelectedProduct] = useState('');
  const [selectedAge, setSelectedAge] = useState('');
  const [userComment, setUserComment] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const hasInitialized = useRef(false);

  useEffect(() => {
    if (!hasInitialized.current) {
      loadProducts();
      addMessage('bot', '¡Hola! 👋 Bienvenido a SaborChat. Me encantaría conocer tu opinión sobre nuestros productos. ¿Empezamos?');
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

  const addMessage = (sender, content, type = 'text') => {
    setMessages(prev => [...prev, { sender, content, type, timestamp: new Date() }]);
  };

  const handleLineSelection = (line) => {
    setSelectedLine(line);
    addMessage('user', `Elegí: ${line}`);
    addMessage('bot', '¡Perfecto! ¿Qué producto de esta línea probaste?', 'products');
    setCurrentStep('select_product');
  };

  const handleProductSelection = (product) => {
    setSelectedProduct(product);
    addMessage('user', product);
    addMessage('bot', '¿Podrías decirme tu edad aproximada para entender mejor tus preferencias?', 'age');
    setCurrentStep('select_age');
  };

  const handleAgeSelection = (age) => {
    setSelectedAge(age);
    const ageLabels = {
      'niño': 'Niño (menor de 12)',
      'adolescente': 'Adolescente (12-17)',
      'adulto': 'Adulto (18-50)',
      'tercera_edad': 'Tercera Edad (50+)'
    };
    addMessage('user', ageLabels[age]);
    addMessage('bot', '¡Genial! Ahora cuéntame, ¿qué te pareció? Puedes hablar sobre el sabor, el precio, el tamaño, o lo que quieras 😊');
    setCurrentStep('write_comment');
  };

  const handleSubmitComment = async () => {
    if (!userComment.trim()) {
      toast.error('Por favor escribe tu comentario');
      return;
    }

    setIsLoading(true);
    addMessage('user', userComment);

    try {
      const response = await createComment({
        linea: selectedLine,
        producto: selectedProduct,
        edad: selectedAge,
        comentario: userComment,
      });

      const sentimentEmoji = {
        positivo: '😊',
        negativo: '😔',
        neutral: '😐',
      };

      const sentimentColor = {
        positivo: 'text-green-600',
        negativo: 'text-red-600',
        neutral: 'text-gray-600',
      };

      // Mensaje con análisis detallado
      const analysisMessage = `
        🎯 Análisis completado con éxito!
        
        ${sentimentEmoji[response.sentimiento]} Tu opinión es: ${response.sentimiento.toUpperCase()}
        📊 Confianza: ${(response.score * 100).toFixed(1)}%
        
        🔤 Tokenización: ${response.num_tokens || 0} tokens procesados
        🧠 Embedding: Vectores de ${response.embedding_dim || 768} dimensiones
        
        ${response.keywords_sentiment?.positivas?.length > 0 ? 
          `✅ Palabras positivas: ${response.keywords_sentiment.positivas.join(', ')}` : ''}
        ${response.keywords_sentiment?.negativas?.length > 0 ? 
          `⚠️ Palabras negativas: ${response.keywords_sentiment.negativas.join(', ')}` : ''}
        
        ¡Tu feedback es muy valioso para nosotros! Gracias por compartirlo.
      `;

      addMessage('bot', analysisMessage.trim());
      
      setTimeout(() => {
        addMessage('bot', '¿Te gustaría dejar otro comentario sobre algún otro producto?', 'restart');
        setCurrentStep('restart');
      }, 1500);

      toast.success('¡Comentario guardado exitosamente!');
    } catch (error) {
      toast.error('Error al guardar comentario');
      addMessage('bot', 'Lo siento, hubo un error. ¿Podrías intentarlo de nuevo?');
    } finally {
      setIsLoading(false);
    }
  };

  const handleRestart = (choice) => {
    if (choice === 'yes') {
      setSelectedLine('');
      setSelectedProduct('');
      setSelectedAge('');
      setUserComment('');
      addMessage('user', 'Sí, quiero dejar otro comentario');
      addMessage('bot', '¡Perfecto! Elige una línea de productos:');
      setCurrentStep('select_line');
    } else {
      addMessage('user', 'No, gracias');
      addMessage('bot', '¡Muchas gracias por tu tiempo! Que tengas un excelente día 🌟');
      setCurrentStep('finished');
    }
  };

  const renderMessageContent = (message) => {
    if (message.type === 'products' && products[selectedLine]) {
      return (
        <div className="space-y-2 mt-3">
          {products[selectedLine].map((product) => (
            <button
              key={product}
              onClick={() => handleProductSelection(product)}
              className="block w-full text-left px-4 py-3 bg-white hover:bg-primary hover:text-white rounded-lg transition-colors duration-200 border border-gray-200"
            >
              {product}
            </button>
          ))}
        </div>
      );
    }

    if (message.type === 'age') {
      return (
        <div className="space-y-2 mt-3">
          <button
            onClick={() => handleAgeSelection('niño')}
            className="block w-full text-left px-4 py-3 bg-white hover:bg-primary hover:text-white rounded-lg transition-colors duration-200 border border-gray-200"
          >
            👶 Niño (menor de 12 años)
          </button>
          <button
            onClick={() => handleAgeSelection('adolescente')}
            className="block w-full text-left px-4 py-3 bg-white hover:bg-primary hover:text-white rounded-lg transition-colors duration-200 border border-gray-200"
          >
            🧑 Adolescente (12-17 años)
          </button>
          <button
            onClick={() => handleAgeSelection('adulto')}
            className="block w-full text-left px-4 py-3 bg-white hover:bg-primary hover:text-white rounded-lg transition-colors duration-200 border border-gray-200"
          >
            👨 Adulto (18-50 años)
          </button>
          <button
            onClick={() => handleAgeSelection('tercera_edad')}
            className="block w-full text-left px-4 py-3 bg-white hover:bg-primary hover:text-white rounded-lg transition-colors duration-200 border border-gray-200"
          >
            👴 Tercera Edad (50+ años)
          </button>
        </div>
      );
    }

    if (message.type === 'restart') {
      return (
        <div className="space-y-2 mt-3">
          <button
            onClick={() => handleRestart('yes')}
            className="block w-full px-4 py-3 bg-primary text-white rounded-lg hover:bg-orange-600 transition-colors duration-200"
          >
            ✅ Sí, quiero comentar otro producto
          </button>
          <button
            onClick={() => handleRestart('no')}
            className="block w-full px-4 py-3 bg-gray-300 text-gray-700 rounded-lg hover:bg-gray-400 transition-colors duration-200"
          >
            ❌ No, gracias
          </button>
        </div>
      );
    }

    return <p>{message.content}</p>;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 to-cyan-50 py-8 px-4">
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-20 h-20 bg-primary rounded-full mb-4 shadow-lg">
            <MessageCircle className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-4xl font-bold text-gray-800 mb-2">SaborChat</h1>
          <p className="text-gray-600">Tu opinión nos ayuda a mejorar 🌟</p>
        </div>

        {/* Chat Container */}
        <div className="bg-white rounded-2xl shadow-2xl overflow-hidden">
          {/* Messages */}
          <div className="h-[500px] overflow-y-auto p-6 space-y-4">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`chat-message ${message.sender === 'user' ? 'user' : 'bot'} ${
                    message.sender === 'bot' ? 'max-w-[85%]' : ''
                  }`}
                >
                  {renderMessageContent(message)}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <div className="chat-message bot">
                  <div className="flex items-center space-x-2">
                    <div className="spinner"></div>
                    <span>Analizando tu comentario...</span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="border-t border-gray-200 p-4 bg-gray-50">
            {currentStep === 'welcome' && (
              <button
                onClick={() => {
                  addMessage('user', '¡Sí, empecemos!');
                  addMessage('bot', 'Perfecto! Elige una línea de productos:');
                  setCurrentStep('select_line');
                }}
                className="w-full btn-primary flex items-center justify-center space-x-2"
              >
                <Sparkles className="w-5 h-5" />
                <span>¡Empecemos!</span>
              </button>
            )}

            {currentStep === 'select_line' && (
              <div className="space-y-2">
                {Object.keys(products).map((line) => (
                  <button
                    key={line}
                    onClick={() => handleLineSelection(line)}
                    className="w-full text-left px-4 py-4 bg-white hover:bg-primary hover:text-white rounded-lg transition-colors duration-200 border-2 border-gray-200 font-semibold"
                  >
                    {line === 'BebidasSabrositas' && '🥤 '}{line === 'ComidaPaLaPancita' && '🍔 '}{line === 'PostresAlCielo' && '🍰 '}
                    {line}
                  </button>
                ))}
              </div>
            )}

            {currentStep === 'write_comment' && (
              <div className="flex space-x-2">
                <input
                  type="text"
                  value={userComment}
                  onChange={(e) => setUserComment(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSubmitComment()}
                  placeholder="Escribe tu comentario aquí..."
                  className="flex-1 px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-primary"
                  disabled={isLoading}
                />
                <button
                  onClick={handleSubmitComment}
                  disabled={isLoading}
                  className="btn-primary px-6"
                >
                  <Send className="w-5 h-5" />
                </button>
              </div>
            )}

            {currentStep === 'finished' && (
              <div className="text-center py-4">
                <p className="text-gray-600">¡Gracias por usar SaborChat! 🎉</p>
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-6 text-sm text-gray-500">
          <p>¿Eres administrador? <a href="/dashboard" className="text-primary hover:underline font-semibold">Ir al Dashboard</a></p>
        </div>
      </div>
    </div>
  );
};

export default Chatbot;
