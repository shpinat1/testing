import { Container, Title, Text, Button, Paper, Stack, TextInput, Textarea, NumberInput, Select, MultiSelect, Group, Table, Badge, ActionIcon } from '@mantine/core'
import { useForm } from '@mantine/form'
import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '@/lib/api'
import { notifications } from '@mantine/notifications'
import { IconEye } from '@tabler/icons-react'

interface VacancyFormData {
  title: string
  location?: string
  work_format?: string
  exp_min_years?: number
  education_levels?: string[]
  languages?: Record<string, string>
  salary_min?: number
  salary_max?: number
  currency?: string
  must_skills?: string[]
  nice_skills?: string[]
  description_text?: string
}

interface CandidateScore {
  candidate_id: number
  candidate_name: string
  score: number
  top_reasons: string[]
  tags: string[]
  show_stoppers: string[]
  dialog_id?: number
}

export function EmployerPage() {
  const [loading, setLoading] = useState(false)
  const [candidates, setCandidates] = useState<CandidateScore[]>([])
  const [selectedVacancy, setSelectedVacancy] = useState<number | null>(null)
  const navigate = useNavigate()

  const form = useForm<VacancyFormData>({
    initialValues: {
      title: '',
      location: '',
      work_format: '',
      exp_min_years: 0,
      education_levels: [],
      languages: {},
      salary_min: 0,
      salary_max: 0,
      currency: 'USD',
      must_skills: [],
      nice_skills: [],
      description_text: ''
    },
    validate: {
      title: (value) => (value.length < 2 ? 'Title must be at least 2 characters' : null),
    },
  })

  const handleSubmit = async (values: VacancyFormData) => {
    setLoading(true)
    
    try {
      const response = await api.post('/vacancies', values)
      const vacancyId = response.data.id
      
      notifications.show({
        title: 'Success',
        message: 'Vacancy created successfully!',
        color: 'green'
      })
      
      // Refresh candidates list
      if (selectedVacancy) {
        loadCandidates(selectedVacancy)
      }
    } catch (error: any) {
      notifications.show({
        title: 'Error',
        message: error.response?.data?.detail || 'Failed to create vacancy',
        color: 'red'
      })
    } finally {
      setLoading(false)
    }
  }

  const loadCandidates = async (vacancyId: number) => {
    try {
      const response = await api.get(`/employer/candidates?vacancy_id=${vacancyId}`)
      setCandidates(response.data)
    } catch (error) {
      console.error('Failed to load candidates:', error)
    }
  }

  const handleViewDialog = (dialogId: number) => {
    navigate(`/dialog/${dialogId}`)
  }

  return (
    <Container size="lg" py="xl">
      <Stack spacing="xl">
        {/* Create Vacancy Form */}
        <Paper withBorder shadow="sm" p="xl" radius="md">
          <Title order={2} mb="md">
            Create Job Vacancy
          </Title>
          
          <form onSubmit={form.onSubmit(handleSubmit)}>
            <Stack spacing="md">
              <TextInput
                label="Job Title"
                placeholder="Enter job title"
                required
                {...form.getInputProps('title')}
              />
              
              <TextInput
                label="Location"
                placeholder="Enter job location"
                {...form.getInputProps('location')}
              />
              
              <Select
                label="Work Format"
                placeholder="Select work format"
                data={[
                  { value: 'remote', label: 'Remote' },
                  { value: 'hybrid', label: 'Hybrid' },
                  { value: 'onsite', label: 'On-site' },
                ]}
                {...form.getInputProps('work_format')}
              />
              
              <NumberInput
                label="Minimum Experience (Years)"
                placeholder="Enter minimum years of experience"
                min={0}
                max={50}
                {...form.getInputProps('exp_min_years')}
              />
              
              <MultiSelect
                label="Required Skills"
                placeholder="Select required skills"
                data={[
                  'JavaScript', 'Python', 'Java', 'React', 'Node.js', 'SQL',
                  'AWS', 'Docker', 'Kubernetes', 'Machine Learning', 'Data Science'
                ]}
                searchable
                creatable
                {...form.getInputProps('must_skills')}
              />
              
              <MultiSelect
                label="Preferred Skills"
                placeholder="Select preferred skills"
                data={[
                  'JavaScript', 'Python', 'Java', 'React', 'Node.js', 'SQL',
                  'AWS', 'Docker', 'Kubernetes', 'Machine Learning', 'Data Science'
                ]}
                searchable
                creatable
                {...form.getInputProps('nice_skills')}
              />
              
              <Group grow>
                <NumberInput
                  label="Minimum Salary"
                  placeholder="Enter minimum salary"
                  min={0}
                  {...form.getInputProps('salary_min')}
                />
                <NumberInput
                  label="Maximum Salary"
                  placeholder="Enter maximum salary"
                  min={0}
                  {...form.getInputProps('salary_max')}
                />
              </Group>
              
              <Select
                label="Currency"
                placeholder="Select currency"
                data={[
                  { value: 'USD', label: 'USD' },
                  { value: 'EUR', label: 'EUR' },
                  { value: 'KZT', label: 'KZT' },
                ]}
                {...form.getInputProps('currency')}
              />
              
              <Textarea
                label="Job Description (Optional)"
                placeholder="Paste job description here for AI parsing..."
                minRows={4}
                {...form.getInputProps('description_text')}
              />
              
              <Group position="right" mt="md">
                <Button type="submit" loading={loading}>
                  Create Vacancy
                </Button>
              </Group>
            </Stack>
          </form>
        </Paper>

        {/* Candidates List */}
        {candidates.length > 0 && (
          <Paper withBorder shadow="sm" p="xl" radius="md">
            <Title order={3} mb="md">
              Matched Candidates
            </Title>
            
            <Table>
              <thead>
                <tr>
                  <th>Candidate</th>
                  <th>Score</th>
                  <th>Top Reasons</th>
                  <th>Tags</th>
                  <th>Show Stoppers</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {candidates.map((candidate) => (
                  <tr key={candidate.candidate_id}>
                    <td>{candidate.candidate_name}</td>
                    <td>
                      <Badge
                        color={candidate.score >= 80 ? 'green' : candidate.score >= 60 ? 'yellow' : 'red'}
                        size="lg"
                      >
                        {candidate.score}%
                      </Badge>
                    </td>
                    <td>
                      <Text size="sm">
                        {candidate.top_reasons.slice(0, 2).join(', ')}
                      </Text>
                    </td>
                    <td>
                      <Text size="sm">
                        {candidate.tags.slice(0, 3).join(', ')}
                      </Text>
                    </td>
                    <td>
                      {candidate.show_stoppers.length > 0 ? (
                        <Badge color="red" size="sm">
                          {candidate.show_stoppers.length} blockers
                        </Badge>
                      ) : (
                        <Text size="sm" c="dimmed">None</Text>
                      )}
                    </td>
                    <td>
                      {candidate.dialog_id && (
                        <ActionIcon
                          variant="subtle"
                          onClick={() => handleViewDialog(candidate.dialog_id!)}
                        >
                          <IconEye size={16} />
                        </ActionIcon>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </Paper>
        )}
      </Stack>
    </Container>
  )
}
