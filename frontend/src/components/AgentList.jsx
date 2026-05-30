import {
  Typography,
  Card,
  CardContent,
  Stack,
  Button,
  CardActions
} from '@mui/material'
import API from '../api/client'

export default function AgentList({ agents = [], onAgentDeleted }) {
  const handleDelete = async (agentId) => {
    try {
      await API.delete(`/agents/${agentId}`)
      if (typeof onAgentDeleted === 'function') {
        onAgentDeleted()
      }
    } catch (error) {
      console.error('Failed to delete agent', error)
      alert('Unable to delete agent. Please try again.')
    }
  }

  return (
    <div>
      <Typography variant="h6" mb={2}>
        Agents
      </Typography>

      {agents.length === 0 ? (
        <Typography variant="body2">No agents found. Create one to get started.</Typography>
      ) : (
        <Stack spacing={2}>
          {agents.map((agent) => (
            <Card key={agent.id}>
              <CardContent>
                <Typography fontWeight="bold">
                  {agent.name || 'Untitled Agent'}
                </Typography>

                <Typography>
                  Role: {agent.role || 'n/a'}
                </Typography>

                <Typography variant="body2">
                  {agent.system_prompt || 'No system prompt provided.'}
                </Typography>
              </CardContent>
              <CardActions>
                <Button
                  color="error"
                  size="small"
                  onClick={() => handleDelete(agent.id)}
                >
                  Delete
                </Button>
              </CardActions>
            </Card>
          ))}
        </Stack>
      )}
    </div>
  )
}