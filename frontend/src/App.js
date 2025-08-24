import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Components
const Header = ({ user, onAuthClick }) => (
  <header className="bg-gradient-to-r from-blue-600 to-purple-700 text-white p-4 shadow-lg">
    <div className="container mx-auto flex justify-between items-center">
      <div className="flex items-center space-x-3">
        <div className="bg-white p-2 rounded-lg">
          <svg className="w-8 h-8 text-blue-600" fill="currentColor" viewBox="0 0 24 24">
            <path d="M23.953 4.57a10 10 0 01-2.825.775 4.958 4.958 0 002.163-2.723c-.951.555-2.005.959-3.127 1.184a4.92 4.92 0 00-8.384 4.482C7.69 8.095 4.067 6.13 1.64 3.162a4.822 4.822 0 00-.666 2.475c0 1.71.87 3.213 2.188 4.096a4.904 4.904 0 01-2.228-.616v.06a4.923 4.923 0 003.946 4.827 4.996 4.996 0 01-2.212.085 4.936 4.936 0 004.604 3.417 9.867 9.867 0 01-6.102 2.105c-.39 0-.779-.023-1.17-.067a13.995 13.995 0 007.557 2.209c9.053 0 13.998-7.496 13.998-13.985 0-.21 0-.42-.015-.63A9.935 9.935 0 0024 4.59z"/>
          </svg>
        </div>
        <div>
          <h1 className="text-2xl font-bold">Twitter Automation</h1>
          <p className="text-blue-100 text-sm">AI-Powered Tweet Generation & Management</p>
        </div>
      </div>
      <div className="flex items-center space-x-4">
        {user ? (
          <div className="flex items-center space-x-3">
            <div className="bg-white bg-opacity-20 px-4 py-2 rounded-lg">
              <span className="text-sm">@{user.username}</span>
            </div>
          </div>
        ) : (
          <button
            onClick={onAuthClick}
            className="bg-white text-blue-600 px-6 py-2 rounded-lg font-semibold hover:bg-blue-50 transition duration-200"
          >
            Connect Twitter
          </button>
        )}
      </div>
    </div>
  </header>
);

const Dashboard = ({ analytics }) => (
  <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
    <h2 className="text-2xl font-bold text-gray-800 mb-6">Dashboard Overview</h2>
    <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
      <div className="bg-gradient-to-br from-blue-500 to-blue-600 p-6 rounded-xl text-white">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-blue-100 text-sm">Extracted Tweets</p>
            <p className="text-3xl font-bold">{analytics?.total_tweets_extracted || 0}</p>
          </div>
          <svg className="w-12 h-12 text-blue-200" fill="currentColor" viewBox="0 0 24 24">
            <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-5 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z"/>
          </svg>
        </div>
      </div>
      
      <div className="bg-gradient-to-br from-green-500 to-green-600 p-6 rounded-xl text-white">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-green-100 text-sm">Generated Tweets</p>
            <p className="text-3xl font-bold">{analytics?.total_tweets_generated || 0}</p>
          </div>
          <svg className="w-12 h-12 text-green-200" fill="currentColor" viewBox="0 0 24 24">
            <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
          </svg>
        </div>
      </div>
      
      <div className="bg-gradient-to-br from-purple-500 to-purple-600 p-6 rounded-xl text-white">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-purple-100 text-sm">Posted Tweets</p>
            <p className="text-3xl font-bold">{analytics?.total_tweets_posted || 0}</p>
          </div>
          <svg className="w-12 h-12 text-purple-200" fill="currentColor" viewBox="0 0 24 24">
            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
          </svg>
        </div>
      </div>
      
      <div className="bg-gradient-to-br from-orange-500 to-orange-600 p-6 rounded-xl text-white">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-orange-100 text-sm">Success Rate</p>
            <p className="text-3xl font-bold">94%</p>
          </div>
          <svg className="w-12 h-12 text-orange-200" fill="currentColor" viewBox="0 0 24 24">
            <path d="M16 6l2.29 2.29-4.88 4.88-4-4L2 16.59 3.41 18l6-6 4 4 6.3-6.29L22 12V6z"/>
          </svg>
        </div>
      </div>
    </div>
  </div>
);

const TweetExtractor = ({ onExtract, isLoading }) => {
  const [topic, setTopic] = useState("");
  const [count, setCount] = useState(10);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (topic.trim()) {
      onExtract(topic.trim(), count);
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Extract Tweets</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Topic or Keyword
          </label>
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            placeholder="Enter topic to search for (e.g., AI, technology, marketing)"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Number of Tweets
          </label>
          <select
            value={count}
            onChange={(e) => setCount(parseInt(e.target.value))}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value={5}>5 tweets</option>
            <option value={10}>10 tweets</option>
            <option value={20}>20 tweets</option>
            <option value={50}>50 tweets</option>
          </select>
        </div>
        <button
          type="submit"
          disabled={isLoading}
          className="w-full bg-gradient-to-r from-blue-500 to-blue-600 text-white py-3 px-6 rounded-lg font-semibold hover:from-blue-600 hover:to-blue-700 transition duration-200 disabled:opacity-50"
        >
          {isLoading ? "Extracting..." : "Extract Tweets"}
        </button>
      </form>
    </div>
  );
};

const TweetGenerator = ({ onGenerate, isLoading }) => {
  const [topic, setTopic] = useState("");
  const [style, setStyle] = useState("formal");
  const [count, setCount] = useState(1);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (topic.trim()) {
      onGenerate({ topic: topic.trim(), style, count });
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Generate Tweets</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Topic
          </label>
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            placeholder="Enter topic for tweet generation"
            required
          />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Style
            </label>
            <select
              value={style}
              onChange={(e) => setStyle(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="formal">Formal</option>
              <option value="casual">Casual</option>
              <option value="professional">Professional</option>
              <option value="informative">Informative</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Number of Tweets
            </label>
            <select
              value={count}
              onChange={(e) => setCount(parseInt(e.target.value))}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value={1}>1 tweet</option>
              <option value={3}>3 tweets</option>
              <option value={5}>5 tweets</option>
            </select>
          </div>
        </div>
        <button
          type="submit"
          disabled={isLoading}
          className="w-full bg-gradient-to-r from-green-500 to-green-600 text-white py-3 px-6 rounded-lg font-semibold hover:from-green-600 hover:to-green-700 transition duration-200 disabled:opacity-50"
        >
          {isLoading ? "Generating..." : "Generate Tweets"}
        </button>
      </form>
    </div>
  );
};

const TweetList = ({ tweets, type, onApprove, onPost, user }) => (
  <div className="bg-white rounded-xl shadow-lg p-6">
    <h2 className="text-2xl font-bold text-gray-800 mb-6">
      {type === "extracted" ? "Extracted Tweets" : "Generated Tweets"}
    </h2>
    {tweets.length === 0 ? (
      <div className="text-center py-12 text-gray-500">
        <svg className="w-16 h-16 mx-auto mb-4 text-gray-300" fill="currentColor" viewBox="0 0 24 24">
          <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-5 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z"/>
        </svg>
        <p>No {type} tweets yet</p>
      </div>
    ) : (
      <div className="space-y-4">
        {tweets.map((tweet) => (
          <div key={tweet.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition duration-200">
            <div className="flex justify-between items-start mb-3">
              <div className="flex-1">
                <p className="text-gray-800 mb-2">{tweet.text || tweet.generated_text}</p>
                <div className="flex items-center space-x-4 text-sm text-gray-500">
                  {tweet.author && <span>By: @{tweet.author}</span>}
                  <span>Style: {tweet.style || "N/A"}</span>
                  <span>{new Date(tweet.created_at).toLocaleDateString()}</span>
                  {tweet.is_filtered && (
                    <span className="bg-yellow-100 text-yellow-800 px-2 py-1 rounded text-xs">
                      Content Filtered
                    </span>
                  )}
                </div>
              </div>
              <div className="flex space-x-2 ml-4">
                {type === "generated" && !tweet.is_approved && (
                  <button
                    onClick={() => onApprove(tweet.id)}
                    className="bg-blue-500 text-white px-3 py-1 rounded text-sm hover:bg-blue-600 transition duration-200"
                  >
                    Approve
                  </button>
                )}
                {type === "generated" && tweet.is_approved && !tweet.posted && user && (
                  <button
                    onClick={() => onPost(tweet.id)}
                    className="bg-green-500 text-white px-3 py-1 rounded text-sm hover:bg-green-600 transition duration-200"
                  >
                    Post to Twitter
                  </button>
                )}
                {tweet.posted && (
                  <span className="bg-green-100 text-green-800 px-2 py-1 rounded text-xs">
                    Posted ✓
                  </span>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    )}
  </div>
);

const TwitterAuth = ({ onAuthComplete }) => {
  const [isAuthenticating, setIsAuthenticating] = useState(false);
  const [authStep, setAuthStep] = useState(1);
  const [oauthToken, setOauthToken] = useState("");
  const [verificationCode, setVerificationCode] = useState("");

  const startAuth = async () => {
    setIsAuthenticating(true);
    try {
      const response = await axios.post(`${API}/auth/twitter/request-token`);
      const { oauth_token } = response.data;
      setOauthToken(oauth_token);
      
      // Open Twitter authorization in new window
      const authUrl = `https://api.twitter.com/oauth/authorize?oauth_token=${oauth_token}`;
      window.open(authUrl, "_blank");
      
      setAuthStep(2);
    } catch (error) {
      console.error("Auth start error:", error);
      alert("Failed to start authentication. Please try again.");
    } finally {
      setIsAuthenticating(false);
    }
  };

  const completeAuth = async () => {
    setIsAuthenticating(true);
    try {
      const response = await axios.post(`${API}/auth/twitter/access-token`, {
        oauth_token: oauthToken,
        oauth_verifier: verificationCode
      });
      
      if (response.data.success) {
        onAuthComplete(response.data.user);
      }
    } catch (error) {
      console.error("Auth complete error:", error);
      alert("Failed to complete authentication. Please try again.");
    } finally {
      setIsAuthenticating(false);
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-8 max-w-md mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-6 text-center">Connect Twitter Account</h2>
      
      {authStep === 1 && (
        <div className="text-center">
          <p className="text-gray-600 mb-6">
            Connect your Twitter account to start extracting and posting tweets automatically.
          </p>
          <button
            onClick={startAuth}
            disabled={isAuthenticating}
            className="w-full bg-blue-500 text-white py-3 px-6 rounded-lg font-semibold hover:bg-blue-600 transition duration-200 disabled:opacity-50"
          >
            {isAuthenticating ? "Starting..." : "Connect Twitter"}
          </button>
        </div>
      )}
      
      {authStep === 2 && (
        <div>
          <p className="text-gray-600 mb-4">
            Please enter the verification code from Twitter:
          </p>
          <input
            type="text"
            value={verificationCode}
            onChange={(e) => setVerificationCode(e.target.value)}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg mb-4 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            placeholder="Enter verification code"
          />
          <button
            onClick={completeAuth}
            disabled={isAuthenticating || !verificationCode.trim()}
            className="w-full bg-green-500 text-white py-3 px-6 rounded-lg font-semibold hover:bg-green-600 transition duration-200 disabled:opacity-50"
          >
            {isAuthenticating ? "Completing..." : "Complete Authentication"}
          </button>
        </div>
      )}
    </div>
  );
};

// Main App Component
function App() {
  const [user, setUser] = useState(null);
  const [showAuth, setShowAuth] = useState(false);
  const [extractedTweets, setExtractedTweets] = useState([]);
  const [generatedTweets, setGeneratedTweets] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [isLoading, setIsLoading] = useState({
    extract: false,
    generate: false
  });

  useEffect(() => {
    loadAnalytics();
    loadTweets();
  }, []);

  const loadAnalytics = async () => {
    try {
      const response = await axios.get(`${API}/analytics`);
      setAnalytics(response.data);
    } catch (error) {
      console.error("Failed to load analytics:", error);
    }
  };

  const loadTweets = async () => {
    try {
      const [extractedResponse, generatedResponse] = await Promise.all([
        axios.get(`${API}/tweets?source=extracted`),
        axios.get(`${API}/tweets/generated`)
      ]);
      
      setExtractedTweets(extractedResponse.data);
      setGeneratedTweets(generatedResponse.data);
    } catch (error) {
      console.error("Failed to load tweets:", error);
    }
  };

  const handleExtractTweets = async (topic, count) => {
    setIsLoading(prev => ({ ...prev, extract: true }));
    try {
      await axios.post(`${API}/tweets/extract?topic=${encodeURIComponent(topic)}&count=${count}`);
      await loadTweets();
      await loadAnalytics();
    } catch (error) {
      console.error("Failed to extract tweets:", error);
      alert("Failed to extract tweets. Please try again.");
    } finally {
      setIsLoading(prev => ({ ...prev, extract: false }));
    }
  };

  const handleGenerateTweets = async (request) => {
    setIsLoading(prev => ({ ...prev, generate: true }));
    try {
      await axios.post(`${API}/tweets/generate`, request);
      await loadTweets();
      await loadAnalytics();
    } catch (error) {
      console.error("Failed to generate tweets:", error);
      alert("Failed to generate tweets. Please try again.");
    } finally {
      setIsLoading(prev => ({ ...prev, generate: false }));
    }
  };

  const handleApproveTweet = async (tweetId) => {
    try {
      await axios.post(`${API}/tweets/${tweetId}/approve`);
      await loadTweets();
    } catch (error) {
      console.error("Failed to approve tweet:", error);
      alert("Failed to approve tweet. Please try again.");
    }
  };

  const handlePostTweet = async (tweetId) => {
    if (!user) {
      alert("Please connect your Twitter account first.");
      return;
    }
    
    try {
      await axios.post(`${API}/tweets/${tweetId}/post?user_id=${user.id}`);
      await loadTweets();
      await loadAnalytics();
      alert("Tweet posted successfully!");
    } catch (error) {
      console.error("Failed to post tweet:", error);
      alert("Failed to post tweet. Please try again.");
    }
  };

  const handleAuthComplete = (userData) => {
    setUser(userData);
    setShowAuth(false);
  };

  if (showAuth) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
        <div className="container mx-auto pt-20">
          <TwitterAuth onAuthComplete={handleAuthComplete} />
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <Header user={user} onAuthClick={() => setShowAuth(true)} />
      
      <main className="container mx-auto px-4 py-8">
        <Dashboard analytics={analytics} />
        
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          <TweetExtractor
            onExtract={handleExtractTweets}
            isLoading={isLoading.extract}
          />
          <TweetGenerator
            onGenerate={handleGenerateTweets}
            isLoading={isLoading.generate}
          />
        </div>
        
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <TweetList
            tweets={extractedTweets}
            type="extracted"
            onApprove={handleApproveTweet}
            onPost={handlePostTweet}
            user={user}
          />
          <TweetList
            tweets={generatedTweets}
            type="generated"
            onApprove={handleApproveTweet}
            onPost={handlePostTweet}
            user={user}
          />
        </div>
      </main>
    </div>
  );
}

export default App;