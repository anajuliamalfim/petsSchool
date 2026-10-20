
<script setup>
import { onMounted, ref } from 'vue';
import { RouterLink } from 'vue-router';

const API_URL = 'http://localhost:3000';

const tutores = ref([]);
const pets = ref([]);
const carregando = ref(false);
const erro = ref('');

async function carregarDados() {
  carregando.value = true;
  erro.value = '';

  try {
    const [resTutores, resPets] = await Promise.all([
      fetch(`${API_URL}/tutores`),
      fetch(`${API_URL}/pets`),
    ]);

    if (!resTutores.ok || !resPets.ok) {
      throw new Error('Não foi possível carregar os dados.');
    }

    tutores.value = await resTutores.json();
    pets.value = await resPets.json();
  } catch (e) {
    erro.value = e.message;
  } finally {
    carregando.value = false;
  }
}

function petsDoTutor(tutor) {
  return pets.value.filter(
    (pet) => String(pet.tutorId) === String(tutor.id)
  );
}

async function excluirTutor(tutor) {
  if (petsDoTutor(tutor).length > 0) {
    alert(
      'Este tutor possui pets vinculados. Remova ou transfira os pets primeiro.'
    );
    return;
  }

  if (!window.confirm('Deseja realmente remover este tutor?')) {
    return;
  }

  try {
    const resposta = await fetch(
      `${API_URL}/tutores/${encodeURIComponent(tutor.id)}`,
      { method: 'DELETE' }
    );

    if (!resposta.ok) {
      throw new Error('Não foi possível excluir o tutor.');
    }

    await carregarDados();
  } catch (e) {
    erro.value = e.message;
  }
}

onMounted(carregarDados);
</script>

<template>
  <div>
    <header class="d-flex justify-content-between align-items-center
                   flex-wrap gap-3 mb-4">
      <div>
        <h1 class="h2 fw-bold">Tutores</h1>
        <p class="text-secondary mb-0">
          Gerencie os tutores e seus pets.
        </p>
      </div>

      <div class="d-flex gap-2">
        <RouterLink to="/pets" class="btn btn-outline-primary">
          Ver Pets
        </RouterLink>
        <RouterLink to="/tutores/novo" class="btn btn-success">
          Novo Tutor
        </RouterLink>
      </div>
    </header>

    <div v-if="erro" class="alert alert-danger">
      {{ erro }}
    </div>

    <div v-if="carregando" class="alert alert-info">
      Carregando tutores
    </div>

    <div v-else class="table-responsive">
      <table class="table table-striped table-hover align-middle">
        <thead class="table-dark">
          <tr>
            <th>ID</th>
            <th>Nome completo</th>
            <td>CPF / CNPJ</td>
            <th>Telefone</th>
            <th>E-mail</th>
            <th>Qtd. pets</th>
            <th>Nomes dos Pets</th>
            <th>Ações</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="tutor in tutores" :key="tutor.id">
            <td>{{ tutor.id }}</td>
            <td>{{ tutor.nome }}</td>
            <td>{{ tutor.cpfCnpj }}</td>
            <td>{{ tutor.telefone }}</td>
            <td>{{ tutor.email }}</td>
            <td>{{ petsDoTutor(tutor).length }}</td>
            <td>
              <span v-if="petsDoTutor(tutor).length">
                {{ petsDoTutor(tutor).map(p => p.nome).join(', ') }}
              </span>
              <span v-else class="text-secondary">
                Nenhum pet
              </span>
            </td>
            <td>
              <div class="d-flex gap-2">
                <RouterLink
                  :to="`/tutores/${tutor.id}`"
                  class="btn btn-sm btn-primary"
                >
                  Detalhes
                </RouterLink>

                <button
                  type="button"
                  class="btn btn-sm btn-danger"
                  @click="excluirTutor(tutor)"
                >
                  Excluir
                </button>
              </div>
            </td>
          </tr>

          <tr v-if="tutores.length === 0">
            <td colspan="6" class="text-center py-4">
              Nenhum tutor cadastrado.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
