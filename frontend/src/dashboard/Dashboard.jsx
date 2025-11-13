import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  BarChart, Bar, PieChart, Pie, LineChart, Line, 
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell 
} from 'recharts';
import { 
  TrendingUp, MessageSquare, ThumbsUp, AlertCircle, 
  BarChart3, Users, Calendar, Download, LogOut, MessagesSquare
} from 'lucide-react';
import toast from 'react-hot-toast';
import {
  getSummary,
  getTopProducts,
  getLeastProducts,
  getSentimentDistribution,
  getProductsByAge,
  getNegativeComments,
  getTrends,
  getWordCloud,
  clearComments
} from '../services/api';
import api from '../services/api';

const COLORS = {
  positivo: '#10b981',
  negativo: '#ef4444',
  neutral: '#6b7280',
};

const Dashboard = () => {
  const navigate = useNavigate();
  const [summary, setSummary] = useState(null);
  const [topProducts, setTopProducts] = useState([]);
  const [leastProducts, setLeastProducts] = useState([]);
  const [sentiments, setSentiments] = useState([]);
  const [productsByAge, setProductsByAge] = useState({});
  const [negativeComments, setNegativeComments] = useState([]);
  const [trends, setTrends] = useState([]);
  const [wordCloud, setWordCloud] = useState({});
  const [allComments, setAllComments] = useState([]);
  const [showAllComments, setShowAllComments] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  // Verificar autenticación
  useEffect(() => {
    const isAuthenticated = localStorage.getItem('isAuthenticated');
    if (!isAuthenticated) {
      navigate('/login');
    }
  }, [navigate]);

  useEffect(() => {
    loadAllData();
    // Actualizar cada 30 segundos
    const interval = setInterval(loadAllData, 30000);
    return () => clearInterval(interval);
  }, []);

  const loadAllData = async () => {
    try {
      const [
        summaryData,
        topProds,
        leastProds,
        sentData,
        byAge,
        negComments,
        trendsData,
        wordData,
        allCommentsData
      ] = await Promise.all([
        getSummary(),
        getTopProducts(5),
        getLeastProducts(5),
        getSentimentDistribution(),
        getProductsByAge(),
        getNegativeComments(10),
        getTrends(7),
        getWordCloud(),
        api.get('/api/comments/all?limit=100')
      ]);

      setSummary(summaryData);
      setTopProducts(topProds.data);
      setLeastProducts(leastProds.data);
      setSentiments(sentData.data);
      setProductsByAge(byAge.data);
      setNegativeComments(negComments.data);
      setTrends(trendsData.data);
      setWordCloud(wordData.data);
      setAllComments(allCommentsData.data.data);
      setIsLoading(false);
    } catch (error) {
      console.error('Error loading data:', error);
      toast.error('Error al cargar datos');
      setIsLoading(false);
    }
  };

  const handleClearData = async () => {
    if (window.confirm('¿Estás seguro de eliminar todos los comentarios? Esta acción no se puede deshacer.')) {
      try {
        await clearComments();
        toast.success('Datos eliminados correctamente');
        loadAllData();
      } catch (error) {
        toast.error('Error al eliminar datos');
      }
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('isAuthenticated');
    localStorage.removeItem('loginTime');
    toast.success('Sesión cerrada');
    navigate('/login');
  };

  const getSentimentColor = (sentiment) => {
    switch(sentiment) {
      case 'positivo': return 'bg-green-100 text-green-800 border-green-300';
      case 'negativo': return 'bg-red-100 text-red-800 border-red-300';
      case 'neutral': return 'bg-gray-100 text-gray-800 border-gray-300';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getSentimentEmoji = (sentiment) => {
    switch(sentiment) {
      case 'positivo': return '😊';
      case 'negativo': return '😔';
      case 'neutral': return '😐';
      default: return '🤔';
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="spinner mb-4"></div>
          <p className="text-gray-600">Cargando análisis...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">📊 Dashboard de Análisis</h1>
              <p className="text-gray-600 mt-1">Panel de control de SaborChat</p>
            </div>
            <div className="flex space-x-3">
              <button
                onClick={() => setShowAllComments(!showAllComments)}
                className="bg-purple-500 hover:bg-purple-600 text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200 flex items-center space-x-2"
              >
                <MessagesSquare className="w-5 h-5" />
                <span>{showAllComments ? 'Ocultar' : 'Ver'} Todos</span>
              </button>
              <button
                onClick={loadAllData}
                className="btn-secondary flex items-center space-x-2"
              >
                <TrendingUp className="w-5 h-5" />
                <span>Actualizar</span>
              </button>
              <button
                onClick={handleClearData}
                className="bg-red-500 hover:bg-red-600 text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200"
              >
                🗑️ Limpiar Datos
              </button>
              <button
                onClick={handleLogout}
                className="bg-gray-700 hover:bg-gray-800 text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200 flex items-center space-x-2"
              >
                <LogOut className="w-5 h-5" />
                <span>Salir</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="card bg-gradient-to-br from-blue-500 to-blue-600 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-blue-100 text-sm font-medium">Total Comentarios</p>
                <p className="text-4xl font-bold mt-2">{summary?.total_comentarios || 0}</p>
              </div>
              <MessageSquare className="w-12 h-12 text-blue-200" />
            </div>
          </div>

          <div className="card bg-gradient-to-br from-green-500 to-green-600 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-green-100 text-sm font-medium">% Positivos</p>
                <p className="text-4xl font-bold mt-2">{summary?.porcentaje_positivo || 0}%</p>
              </div>
              <ThumbsUp className="w-12 h-12 text-green-200" />
            </div>
          </div>

          <div className="card bg-gradient-to-br from-purple-500 to-purple-600 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-purple-100 text-sm font-medium">Producto Favorito</p>
                <p className="text-2xl font-bold mt-2">{summary?.producto_favorito || 'N/A'}</p>
              </div>
              <TrendingUp className="w-12 h-12 text-purple-200" />
            </div>
          </div>
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Top Products */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4 flex items-center">
              <BarChart3 className="w-6 h-6 mr-2 text-primary" />
              🏆 Top 5 Productos Más Pedidos
            </h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={topProducts}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="producto" angle={-45} textAnchor="end" height={100} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="cantidad" fill="#f97316" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Sentiment Distribution */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4 flex items-center">
              <ThumbsUp className="w-6 h-6 mr-2 text-green-500" />
              😊 Distribución de Sentimientos
            </h2>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={sentiments}
                  dataKey="cantidad"
                  nameKey="sentimiento"
                  cx="50%"
                  cy="50%"
                  outerRadius={100}
                  label={(entry) => `${entry.sentimiento}: ${entry.cantidad}`}
                >
                  {sentiments.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[entry.sentimiento] || '#gray'} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>

          {/* Least Products */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4 flex items-center">
              <AlertCircle className="w-6 h-6 mr-2 text-orange-500" />
              📉 Productos Menos Pedidos
            </h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={leastProducts}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="producto" angle={-45} textAnchor="end" height={100} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="cantidad" fill="#ef4444" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Trends */}
          <div className="card">
            <h2 className="text-xl font-bold mb-4 flex items-center">
              <Calendar className="w-6 h-6 mr-2 text-blue-500" />
              📈 Tendencias (Últimos 7 días)
            </h2>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="fecha" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="total_comentarios" stroke="#8884d8" name="Comentarios" />
                <Line type="monotone" dataKey="sentimiento_promedio" stroke="#82ca9d" name="Sentimiento" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Products by Age */}
        <div className="card mb-8">
          <h2 className="text-xl font-bold mb-4 flex items-center">
            <Users className="w-6 h-6 mr-2 text-cyan-500" />
            👥 Productos por Grupo de Edad
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            {Object.entries(productsByAge).map(([age, products]) => (
              <div key={age} className="bg-gray-50 p-4 rounded-lg">
                <h3 className="font-semibold text-lg mb-3 capitalize">
                  {age === 'niño' && '👶 Niños'}
                  {age === 'adolescente' && '🧑 Adolescentes'}
                  {age === 'adulto' && '👨 Adultos (18-50)'}
                  {age === 'tercera_edad' && '👴 Tercera Edad (50+)'}
                </h3>
                <ul className="space-y-2">
                  {products.slice(0, 5).map((product, index) => (
                    <li key={index} className="flex justify-between text-sm">
                      <span className="text-gray-700">{product.producto}</span>
                      <span className="font-semibold text-primary">{product.cantidad}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        {/* Negative Comments */}
        <div className="card mb-8">
          <h2 className="text-xl font-bold mb-4 flex items-center">
            <AlertCircle className="w-6 h-6 mr-2 text-red-500" />
            ⚠️ Comentarios Negativos Recientes
          </h2>
          <div className="space-y-3">
            {negativeComments.length > 0 ? (
              negativeComments.map((comment) => (
                <div key={comment.id} className="bg-red-50 border-l-4 border-red-500 p-4 rounded">
                  <div className="flex justify-between items-start mb-2">
                    <span className="font-semibold text-red-800">{comment.producto}</span>
                    <span className="text-xs text-red-600">
                      {new Date(comment.timestamp).toLocaleDateString()}
                    </span>
                  </div>
                  <p className="text-gray-700 text-sm">{comment.comentario}</p>
                </div>
              ))
            ) : (
              <p className="text-gray-500 text-center py-8">¡No hay comentarios negativos! 🎉</p>
            )}
          </div>
        </div>

        {/* Word Cloud */}
        <div className="card">
          <h2 className="text-xl font-bold mb-4 flex items-center">
            <MessageSquare className="w-6 h-6 mr-2 text-purple-500" />
            💬 Palabras Más Mencionadas
          </h2>
          <div className="flex flex-wrap gap-3">
            {Object.entries(wordCloud).map(([word, freq]) => (
              <span
                key={word}
                className="px-4 py-2 bg-purple-100 text-purple-800 rounded-full font-medium"
                style={{ fontSize: `${Math.min(12 + freq, 24)}px` }}
              >
                {word} ({freq})
              </span>
            ))}
          </div>
        </div>

        {/* All Comments Section */}
        {showAllComments && (
          <div className="card">
            <h2 className="text-xl font-bold mb-4 flex items-center">
              <MessagesSquare className="w-6 h-6 mr-2 text-purple-500" />
              📝 Todos los Comentarios ({allComments.length})
            </h2>
            <div className="space-y-3 max-h-[600px] overflow-y-auto">
              {allComments.length > 0 ? (
                allComments.map((comment) => (
                  <div 
                    key={comment.id} 
                    className={`border-l-4 p-4 rounded ${
                      comment.sentimiento === 'positivo' ? 'border-green-500 bg-green-50' :
                      comment.sentimiento === 'negativo' ? 'border-red-500 bg-red-50' :
                      'border-gray-500 bg-gray-50'
                    }`}
                  >
                    <div className="flex justify-between items-start mb-2">
                      <div className="flex items-center space-x-2">
                        <span className="font-semibold text-gray-800">{comment.producto}</span>
                        <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${getSentimentColor(comment.sentimiento)}`}>
                          {getSentimentEmoji(comment.sentimiento)} {comment.sentimiento.toUpperCase()}
                        </span>
                        <span className="text-xs text-gray-500 bg-gray-200 px-2 py-1 rounded">
                          {comment.linea}
                        </span>
                      </div>
                      <div className="text-right">
                        <span className="text-xs text-gray-600 block">
                          {new Date(comment.timestamp).toLocaleDateString('es-ES')}
                        </span>
                        <span className="text-xs text-gray-500">
                          {new Date(comment.timestamp).toLocaleTimeString('es-ES')}
                        </span>
                      </div>
                    </div>
                    <p className="text-gray-700 text-sm mb-2">{comment.comentario}</p>
                    <div className="flex items-center space-x-3 text-xs text-gray-600">
                      <span className="flex items-center">
                        <Users className="w-3 h-3 mr-1" />
                        {comment.edad === 'niño' && '👶 Niño'}
                        {comment.edad === 'adolescente' && '🧑 Adolescente'}
                        {comment.edad === 'adulto' && '👨 Adulto (18-50)'}
                        {comment.edad === 'tercera_edad' && '👴 Tercera Edad (50+)'}
                      </span>
                      <span className="text-gray-400">•</span>
                      <span>Confianza: {(comment.score * 100).toFixed(1)}%</span>
                    </div>
                  </div>
                ))
              ) : (
                <p className="text-gray-500 text-center py-8">No hay comentarios todavía</p>
              )}
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="text-center mt-8 text-sm text-gray-500">
          <p>
            <a href="/" className="text-primary hover:underline font-semibold">
              ← Volver al Chatbot
            </a>
          </p>
          <p className="mt-2">Última actualización: {new Date(summary?.ultima_actualizacion).toLocaleString()}</p>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
