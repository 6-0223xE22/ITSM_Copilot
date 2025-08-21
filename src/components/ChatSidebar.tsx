import React, { useState } from 'react';
import {
  Box,
  List,
  ListItem,
  ListItemButton,
  ListItemText,
  Button,
  Typography,
  IconButton,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Divider,
  Paper,
  Menu,
  MenuItem,
  DialogContentText,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  MoreVert as MoreVertIcon,
  Logout as LogoutIcon,
} from '@mui/icons-material';
import { useChat } from '../contexts/ChatContext';
import { useAuth } from '../contexts/AuthContext';
import { Chat } from '../types';

interface ChatSidebarProps {
  width: number;
  visible?: boolean;
}

const ChatSidebar: React.FC<ChatSidebarProps> = ({ width, visible = true }) => {
  const {
    chats,
    selectedChat,
    createChat,
    selectChat,
    renameChat,
    deleteChat,
    loading,
  } = useChat();
  
  const { user, logout } = useAuth();
  
  const [searchTerm, setSearchTerm] = useState('');
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [editingChat, setEditingChat] = useState<Chat | null>(null);
  const [deletingChat, setDeletingChat] = useState<Chat | null>(null);
  const [newChatName, setNewChatName] = useState('');
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const [contextMenuChat, setContextMenuChat] = useState<Chat | null>(null);

  const filteredChats = chats.filter(chat =>
    chat.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleCreateChat = async () => {
    await createChat();
  };

  const handleChatSelect = async (chatId: string) => {
    await selectChat(chatId);
  };

  const handleRenameClick = (chat: Chat) => {
    setEditingChat(chat);
    setNewChatName(chat.name);
    setRenameDialogOpen(true);
    setAnchorEl(null);
  };

  const handleRenameSubmit = async () => {
    if (editingChat && newChatName.trim()) {
      await renameChat(editingChat.id, newChatName.trim());
      setRenameDialogOpen(false);
      setEditingChat(null);
      setNewChatName('');
    }
  };

  const handleRenameCancel = () => {
    setRenameDialogOpen(false);
    setEditingChat(null);
    setNewChatName('');
  };

  const handleDeleteClick = (chat: Chat) => {
    setDeletingChat(chat);
    setDeleteDialogOpen(true);
    setAnchorEl(null);
  };

  const handleDeleteConfirm = async () => {
    if (deletingChat) {
      await deleteChat(deletingChat.id);
      setDeleteDialogOpen(false);
      setDeletingChat(null);
    }
  };

  const handleDeleteCancel = () => {
    setDeleteDialogOpen(false);
    setDeletingChat(null);
  };

  const handleContextMenu = (event: React.MouseEvent<HTMLElement>, chat: Chat) => {
    event.preventDefault();
    event.stopPropagation();
    setAnchorEl(event.currentTarget);
    setContextMenuChat(chat);
  };

  const handleCloseContextMenu = () => {
    setAnchorEl(null);
    setContextMenuChat(null);
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now.getTime() - date.getTime());
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 1) {
      return 'Today';
    } else if (diffDays === 2) {
      return 'Yesterday';
    } else if (diffDays <= 7) {
      return `${diffDays - 1} days ago`;
    } else {
      return date.toLocaleDateString();
    }
  };

  return (
    <Paper
      sx={{
        width,
        height: '100vh',
        display: 'flex',
        flexDirection: 'column',
        borderRadius: 0,
        borderRight: '1px solid #333',
        backgroundColor: '#1a1a1a',
        color: '#ffffff',
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      {/* Header with ITSM CoPilot Branding */}
      <Box 
        sx={{ 
          p: 3, 
          borderBottom: '1px solid #333', 
          backgroundColor: '#1a1a1a',
          position: 'sticky',
          top: 0,
          zIndex: 10,
        }} 
      >
        {/* ITSM Co-Pilot Title with User Info and Logout */}
        <Box 
          sx={{ 
            mb: 3, 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'space-between',
          }} 
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Typography
              variant="h5"
              sx={{
                fontWeight: 700,
                color: '#FFFFFF',
                fontSize: '1.5rem',
                letterSpacing: '-0.5px',
                fontFamily: 'system-ui, -apple-system, sans-serif',
              }}
            >
              ITSM
            </Typography>
            <Typography
              variant="h5"
              sx={{
                fontWeight: 700,
                color: '#F15840',
                fontSize: '1.5rem',
                letterSpacing: '-0.5px',
                fontFamily: 'system-ui, -apple-system, sans-serif',
              }}
            >
              Co-Pilot
            </Typography>
          </Box>
          
          <IconButton
            onClick={logout}
            size="small"
            sx={{
              color: '#b3b3b3',
              '&:hover': {
                color: '#ffffff',
                backgroundColor: 'rgba(255, 255, 255, 0.1)',
              },
            }}
            title={user?.email || "Logout"}
          >
            <LogoutIcon fontSize="small" />
          </IconButton>
        </Box>
        
        {/* User Email Display */}
        <Typography 
          variant="body2" 
          sx={{ 
            color: '#b3b3b3', 
            mb: 2, 
            textAlign: 'center',
            fontSize: '0.8rem',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}
        >
          {user?.email}
        </Typography>

        <Button
          fullWidth
          variant="contained"
          startIcon={<AddIcon sx={{ color: '#ffffff' }} />}
          onClick={handleCreateChat}
          disabled={loading}
          sx={{ 
            mb: 2,
            py: 1.2,
            backgroundColor: '#333333', // Updated to requested color
            color: '#ffffff',
            borderRadius: 2,
            fontWeight: 500,
            fontSize: '0.875rem',
            textTransform: 'none',
            border: '1px solid transparent',
            transition: 'all 0.2s ease-in-out',
            '&:hover': {
              backgroundColor: '#3c3c3c', // Slightly lighter on hover
              transform: 'translateY(-1px)',
              boxShadow: '0 4px 12px rgba(51, 51, 51, 0.3)',
            },
            '&:disabled': {
              backgroundColor: '#444',
              color: '#888',
              transform: 'none',
              boxShadow: 'none',
            },
          }}
        >
          New
        </Button>

        <TextField
          fullWidth
          size="small"
          placeholder="Search chats..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          sx={{
            '& .MuiInputBase-input': {
              color: '#ffffff',
              fontSize: '0.875rem',
            },
            '& .MuiInputBase-input::placeholder': {
              color: '#b3b3b3',
              opacity: 1,
            },
            '& .MuiOutlinedInput-root': {
              backgroundColor: '#2a2a2a',
              borderRadius: 1.5,
              '& fieldset': {
                borderColor: '#444',
              },
              '&:hover fieldset': {
                borderColor: '#333333', // Updated to requested color
              },
              '&.Mui-focused fieldset': {
                borderColor: '#333333', // Updated to requested color
              },
            },
          }}
        />
      </Box>

      {/* Chat List */}
      <Box 
        sx={{ 
          flex: 1, 
          overflow: 'auto',
          '&::-webkit-scrollbar': {
            width: '8px',
          },
          '&::-webkit-scrollbar-track': {
            backgroundColor: '#2a2a2a',
          },
          '&::-webkit-scrollbar-thumb': {
            backgroundColor: '#333333', // Updated to requested color
            borderRadius: '4px',
          },
          '&::-webkit-scrollbar-thumb:hover': {
            backgroundColor: '#3c3c3c', // Slightly lighter on hover
          },
        }}
      >
        <List sx={{ p: 0 }}>
          {filteredChats.map((chat) => (
            <ListItem key={chat.id} disablePadding>
              <ListItemButton
                selected={selectedChat?.id === chat.id}
                onClick={() => handleChatSelect(chat.id)}
                onContextMenu={(e) => handleContextMenu(e, chat)}
                sx={{
                  mx: 1,
                  mb: 0.5,
                  borderRadius: 1,
                  color: '#ffffff',
                  transition: 'all 0.2s ease-in-out',
                  '&.Mui-selected': {
                    backgroundColor: '#333333', // Updated to requested color
                    color: '#FFFFFF',
                    '&:hover': {
                      backgroundColor: '#3c3c3c', // Slightly lighter on hover
                    },
                  },
                  '&:hover': {
                    backgroundColor: '#2a2a2a',
                  },
                }}
              >
                <ListItemText
                  primary={chat.name}
                  secondary={formatDate(chat.updated_at)}
                  primaryTypographyProps={{
                    noWrap: true,
                    fontSize: '0.9rem',
                    fontWeight: selectedChat?.id === chat.id ? 'bold' : 'normal',
                    color: selectedChat?.id === chat.id ? '#FFFFFF' : '#ffffff',
                  }}
                  secondaryTypographyProps={{
                    fontSize: '0.75rem',
                    color: selectedChat?.id === chat.id ? '#FFFFFF' : '#b3b3b3',
                  }}
                />
                <IconButton
                  size="small"
                  onClick={(e) => handleContextMenu(e, chat)}
                  sx={{ 
                    ml: 1,
                    color: selectedChat?.id === chat.id ? '#FFFFFF' : '#b3b3b3',
                    '&:hover': {
                      backgroundColor: 'rgba(255, 255, 255, 0.1)',
                    },
                  }}
                >
                  <MoreVertIcon fontSize="small" />
                </IconButton>
              </ListItemButton>
            </ListItem>
          ))}
          {filteredChats.length === 0 && (
            <Box sx={{ p: 3, textAlign: 'center' }}>
              <Typography sx={{ color: '#b3b3b3', fontSize: '0.9rem' }}>
                No chats found
              </Typography>
            </Box>
          )}
        </List>
      </Box>

      {/* Context Menu */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleCloseContextMenu}
        PaperProps={{
          sx: {
            backgroundColor: '#2a2a2a',
            color: '#ffffff',
            border: '1px solid #444',
          },
        }}
      >
        <MenuItem
          onClick={() => {
            if (contextMenuChat) {
              handleRenameClick(contextMenuChat);
            }
          }}
          sx={{
            '&:hover': {
              backgroundColor: '#3a3a3a',
            },
          }}
        >
          <EditIcon sx={{ mr: 1, color: '#b3b3b3' }} fontSize="small" />
          Rename
        </MenuItem>
        <MenuItem
          onClick={() => {
            if (contextMenuChat) {
              handleDeleteClick(contextMenuChat);
            }
          }}
          sx={{ 
            color: '#ff6b6b',
            '&:hover': {
              backgroundColor: '#3a3a3a',
            },
          }}
        >
          <DeleteIcon sx={{ mr: 1 }} fontSize="small" />
          Delete
        </MenuItem>
      </Menu>

      {/* Rename Dialog */}
      <Dialog 
        open={renameDialogOpen} 
        onClose={handleRenameCancel}
        PaperProps={{
          sx: {
            backgroundColor: '#2a2a2a',
            color: '#ffffff',
          },
        }}
      >
        <DialogTitle sx={{ color: '#ffffff' }}>Rename Chat</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Chat Name"
            fullWidth
            variant="outlined"
            value={newChatName}
            onChange={(e) => setNewChatName(e.target.value)}
            onKeyPress={(e) => {
              if (e.key === 'Enter') {
                handleRenameSubmit();
              }
            }}
            sx={{
              '& .MuiInputLabel-root': {
                color: '#b3b3b3',
              },
              '& .MuiInputBase-input': {
                color: '#ffffff',
              },
              '& .MuiOutlinedInput-root': {
                backgroundColor: '#1a1a1a',
                '& fieldset': {
                  borderColor: '#444',
                },
                '&:hover fieldset': {
                  borderColor: '#333333', // Updated to requested color
                },
                '&.Mui-focused fieldset': {
                  borderColor: '#333333', // Updated to requested color
                },
              },
            }}
          />
        </DialogContent>
        <DialogActions>
          <Button 
            onClick={handleRenameCancel}
            sx={{ color: '#b3b3b3' }}
          >
            Cancel
          </Button>
          <Button 
            onClick={handleRenameSubmit} 
            variant="contained"
            sx={{
              backgroundColor: '#333333', // Updated to requested color
              '&:hover': {
                backgroundColor: '#3c3c3c', // Slightly lighter on hover
              },
            }}
          >
            Save
          </Button>
        </DialogActions>
      </Dialog>

      {/* Delete Confirmation Dialog */}
      <Dialog 
        open={deleteDialogOpen} 
        onClose={handleDeleteCancel}
        PaperProps={{
          sx: {
            backgroundColor: '#2a2a2a',
            color: '#ffffff',
          },
        }}
      >
        <DialogTitle sx={{ color: '#ffffff' }}>Delete Chat</DialogTitle>
        <DialogContent>
          <DialogContentText sx={{ color: '#b3b3b3' }}>
            Are you sure you want to delete "{deletingChat?.name}"? This action cannot be undone.
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button 
            onClick={handleDeleteCancel}
            sx={{ color: '#b3b3b3' }}
          >
            Cancel
          </Button>
          <Button 
            onClick={handleDeleteConfirm} 
            variant="contained"
            sx={{
              backgroundColor: '#ff6b6b',
              '&:hover': {
                backgroundColor: '#ff5252',
              },
            }}
          >
            Delete
          </Button>
        </DialogActions>
      </Dialog>
    </Paper>
  );
};

export default ChatSidebar;
